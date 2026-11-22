import tkinter as tk
from tkinter import ttk, messagebox

from scheduler.algorithms import ALGORITHMS
from scheduler.presets import PRESETS
from scheduler.compare import compare_all, best_algorithms
from scheduler.stepper import Stepper
from .model import TaskTable
from .gantt_layout import layout_gantt

BG, FG, ACCENT = "#0b0f14", "#00ff9c", "#ff2e88"


class App(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("CyberBreach: Mainframe Execution Scheduler")
        self.configure(bg=BG)
        self.geometry("1000x860")
        self.table = TaskTable()
        self._style()
        self._build_form()
        self._build_tasks()
        self._build_controls()
        self._build_results()

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=FG, fieldbackground="#111820")
        s.configure("Treeview", background="#111820", foreground=FG, fieldbackground="#111820")
        s.configure("Treeview.Heading", background="#1b2530", foreground=ACCENT)

    # --- widgets -------------------------------------------------------
    def _build_form(self):
        f = ttk.LabelFrame(self, text=" New script ")
        f.pack(fill="x", padx=10, pady=(10, 4))
        self.entries = {}
        for i, (key, label, default) in enumerate(
                [("pid", "Name", ""), ("arrival", "Arrival", "0"),
                 ("burst", "Burst", ""), ("priority", "Priority", "5")]):
            ttk.Label(f, text=label).grid(row=0, column=i * 2, padx=4, pady=6)
            e = ttk.Entry(f, width=18 if key == "pid" else 6)
            e.insert(0, default)
            e.grid(row=0, column=i * 2 + 1, padx=4)
            self.entries[key] = e
        ttk.Button(f, text="Add", command=self.on_add).grid(row=0, column=8, padx=8)

    def _build_tasks(self):
        f = ttk.LabelFrame(self, text=" Script queue ")
        f.pack(fill="both", expand=True, padx=10, pady=4)
        cols = ("pid", "arrival", "burst", "priority")
        self.task_view = ttk.Treeview(f, columns=cols, show="headings", height=6)
        for c in cols:
            self.task_view.heading(c, text=c.capitalize())
            self.task_view.column(c, width=120 if c != "pid" else 220)
        self.task_view.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        side = ttk.Frame(f)
        side.pack(side="right", padx=6)
        ttk.Button(side, text="Remove selected", command=self.on_remove).pack(pady=2)
        ttk.Button(side, text="Clear all", command=self.on_clear).pack(pady=2)

    def _build_controls(self):
        f = ttk.Frame(self)
        f.pack(fill="x", padx=10, pady=4)
        ttk.Label(f, text="Mission:").pack(side="left")
        self.preset_var = tk.StringVar()
        self.preset_box = ttk.Combobox(f, textvariable=self.preset_var, state="readonly",
                                       values=[PRESETS[k][0] for k in PRESETS], width=50)
        self.preset_box.pack(side="left", padx=4)
        ttk.Button(f, text="Load", command=self.on_load_preset).pack(side="left")
        ttk.Label(f, text="   Algorithm:").pack(side="left")
        self.algo_var = tk.StringVar(value="FCFS")
        ttk.Combobox(f, textvariable=self.algo_var, state="readonly",
                     values=list(ALGORITHMS), width=10).pack(side="left", padx=4)
        ttk.Button(f, text="RUN", command=self.on_run).pack(side="left", padx=8)
        ttk.Button(f, text="Compare all", command=self.on_compare).pack(side="left")

    def _build_results(self):
        f = ttk.LabelFrame(self, text=" Results ")
        f.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        cols = ("pid", "CT", "TAT", "WT", "RT")
        self.result_view = ttk.Treeview(f, columns=cols, show="headings", height=6)
        for c in cols:
            self.result_view.heading(c, text=c)
            self.result_view.column(c, width=120 if c != "pid" else 220)
        self.result_view.pack(fill="both", expand=True, padx=4, pady=4)
        self.avg_label = ttk.Label(f, text="")
        self.avg_label.pack(anchor="w", padx=6, pady=(0, 4))
        self.canvas = tk.Canvas(f, height=180, bg="#111820", highlightthickness=0)
        self.canvas.pack(fill="x", padx=4, pady=4)
        self.canvas.bind("<Configure>", lambda e: self.draw_gantt())
        self.gantt = None
        self.stepper = None
        self.playing = False
        self._build_stepper(f)

    def _build_stepper(self, parent):
        bar = ttk.Frame(parent)
        bar.pack(fill="x", padx=4)
        ttk.Button(bar, text="Reset", command=self.on_reset).pack(side="left")
        ttk.Button(bar, text="Step +1 cycle", command=self.on_step).pack(side="left", padx=4)
        self.play_btn = ttk.Button(bar, text="Play", command=self.on_play)
        self.play_btn.pack(side="left")
        self.cycle_label = ttk.Label(bar, text="")
        self.cycle_label.pack(side="left", padx=10)
        cols = ("pid", "status", "remaining")
        self.pcb_view = ttk.Treeview(parent, columns=cols, show="headings", height=4)
        for c in cols:
            self.pcb_view.heading(c, text={"pid": "PCB", "status": "Status",
                                           "remaining": "Remaining burst"}[c])
            self.pcb_view.column(c, width=120 if c != "pid" else 220)
        for status, color in (("RUNNING", "#00ff9c"), ("PREEMPTED", "#ff2e88"),
                              ("DONE", "#667788"), ("READY", "#ffd166"),
                              ("NOT_ARRIVED", "#445566")):
            self.pcb_view.tag_configure(status, foreground=color)
        self.pcb_view.pack(fill="x", padx=4, pady=4)
        self.log = tk.Text(parent, height=5, bg="#111820", fg=FG, state="disabled",
                           font=("Consolas", 9))
        self.log.pack(fill="x", padx=4, pady=(0, 4))

    # --- actions -------------------------------------------------------
    def refresh_tasks(self):
        self.task_view.delete(*self.task_view.get_children())
        for p in self.table.procs:
            self.task_view.insert("", "end", iid=p.pid,
                                  values=(p.pid, p.arrival, p.burst, p.priority))

    def on_add(self):
        try:
            self.table.add(*(self.entries[k].get() for k in ("pid", "arrival", "burst", "priority")))
        except ValueError as e:
            messagebox.showerror("Invalid input", str(e))
            return
        self.entries["pid"].delete(0, "end")
        self.entries["burst"].delete(0, "end")
        self.refresh_tasks()

    def on_remove(self):
        for iid in self.task_view.selection():
            self.table.remove(iid)
        self.refresh_tasks()

    def on_clear(self):
        self.table.clear()
        self.refresh_tasks()

    def on_load_preset(self):
        names = [PRESETS[k][0] for k in PRESETS]
        if self.preset_var.get() in names:
            self.table.load_preset(list(PRESETS)[names.index(self.preset_var.get())])
            self.refresh_tasks()

    def draw_gantt(self):
        """Draw self.gantt on the canvas (also called when the window is resized)."""
        c = self.canvas
        c.delete("all")
        if not self.gantt:
            return
        upto = self.stepper.t if self.stepper else None
        rects, ticks, height, labels = layout_gantt(self.gantt, max(c.winfo_width(), 400),
                                                    upto=upto)
        c.config(height=height)
        for y, pid in labels:
            c.create_text(8, y, text=pid, anchor="w", fill=FG, font=("Consolas", 9))
        for r in rects:
            c.create_rectangle(r["x0"], r["y0"], r["x1"], r["y1"], fill=r["color"], outline=BG)
        for x, t in ticks:
            c.create_text(x, height - 12, text=str(t), fill="#8899aa", font=("Consolas", 8))

    def on_compare(self):
        if not self.table.procs:
            messagebox.showerror("Cannot compare", "Add at least one script first")
            return
        results = compare_all(self.table.procs)
        best = best_algorithms(results)
        lines = [f"{n:<9} Avg TAT {r['avg']['TAT']:6.2f}   Avg WT {r['avg']['WT']:6.2f}   "
                 f"Avg RT {r['avg']['RT']:6.2f}" + ("   <- best WT" if n in best else "")
                 for n, r in results.items()]
        messagebox.showinfo("Algorithm comparison", "\n".join(lines))

    def on_run(self):
        try:
            self.gantt, rows, avg = self.table.run(self.algo_var.get())
        except ValueError as e:
            messagebox.showerror("Cannot run", str(e))
            return
        self.result_view.delete(*self.result_view.get_children())
        for pid, r in rows.items():
            self.result_view.insert("", "end", values=(pid, r["CT"], r["TAT"], r["WT"], r["RT"]))
        self.avg_label.config(
            text=f"Avg TAT = {avg['TAT']:.2f}   Avg WT = {avg['WT']:.2f}   Avg RT = {avg['RT']:.2f}")
        self.stepper = Stepper(self.table.procs, self.gantt)
        self.stepper.t = self.stepper.total  # show the whole run; Reset to step through it
        self.playing = False
        self.play_btn.config(text="Play")
        self.write_log(clear=True)
        self.refresh_stepper()

    def refresh_stepper(self):
        self.draw_gantt()
        self.pcb_view.delete(*self.pcb_view.get_children())
        if self.stepper:
            for pid, st in self.stepper.pcb_state().items():
                self.pcb_view.insert("", "end", values=(pid, st["status"], st["remaining"]),
                                     tags=(st["status"],))
            self.cycle_label.config(text=f"cycle {self.stepper.t} / {self.stepper.total}")

    def write_log(self, lines=(), clear=False):
        self.log.config(state="normal")
        if clear:
            self.log.delete("1.0", "end")
        for line in lines:
            self.log.insert("end", line + "\n")
        self.log.see("end")
        self.log.config(state="disabled")

    def on_step(self):
        if not self.stepper or self.stepper.finished:
            return
        self.write_log(self.stepper.step())
        self.refresh_stepper()

    def on_reset(self):
        if not self.stepper:
            return
        self.playing = False
        self.play_btn.config(text="Play")
        self.stepper.reset()
        self.write_log(clear=True)
        self.refresh_stepper()

    def on_play(self):
        if not self.stepper:
            return
        self.playing = not self.playing
        self.play_btn.config(text="Pause" if self.playing else "Play")
        if self.playing:
            if self.stepper.finished:
                self.on_reset()
                self.playing = True
                self.play_btn.config(text="Pause")
            self._tick()

    def _tick(self):
        if not self.playing:
            return
        if self.stepper.finished:
            self.playing = False
            self.play_btn.config(text="Play")
            return
        self.on_step()
        self.after(500, self._tick)


def run():
    App().mainloop()
