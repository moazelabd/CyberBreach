import tkinter as tk
from tkinter import ttk, messagebox

from scheduler.engine import ALL_NAMES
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
        self.geometry("1050x940")
        self.table = TaskTable()
        self.rects = []
        self._style()
        self._build_form()
        self._build_tasks()
        self._build_controls()
        self._build_status()
        self._build_results()

    def _style(self):
        s = ttk.Style(self)
        s.theme_use("clam")
        s.configure(".", background=BG, foreground=FG, fieldbackground="#111820")
        s.configure("Treeview", background="#111820", foreground=FG, fieldbackground="#111820")
        s.configure("Treeview.Heading", background="#1b2530", foreground=ACCENT)
        s.configure("Trace.Horizontal.TProgressbar", troughcolor="#111820", background=FG)
        s.configure("Danger.Horizontal.TProgressbar", troughcolor="#111820", background=ACCENT)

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
        self.task_view = ttk.Treeview(f, columns=cols, show="headings", height=5)
        for c in cols:
            self.task_view.heading(c, text=c.capitalize())
            self.task_view.column(c, width=120 if c != "pid" else 220)
        self.task_view.pack(side="left", fill="both", expand=True, padx=4, pady=4)
        side = ttk.Frame(f)
        side.pack(side="right", padx=6)
        ttk.Button(side, text="Remove selected", command=self.on_remove).pack(pady=2)
        ttk.Button(side, text="Clear all", command=self.on_clear).pack(pady=2)
        ttk.Button(side, text="AI Co-Pilot advice", command=self.on_advise).pack(pady=2)

    def _build_controls(self):
        f = ttk.Frame(self)
        f.pack(fill="x", padx=10, pady=4)
        ttk.Label(f, text="Mission:").pack(side="left")
        self.preset_var = tk.StringVar()
        self.preset_box = ttk.Combobox(f, textvariable=self.preset_var, state="readonly",
                                       values=[PRESETS[k][0] for k in PRESETS], width=48)
        self.preset_box.pack(side="left", padx=4)
        ttk.Button(f, text="Load", command=self.on_load_preset).pack(side="left")

        g = ttk.Frame(self)
        g.pack(fill="x", padx=10, pady=4)
        ttk.Label(g, text="Algorithm:").pack(side="left")
        self.algo_var = tk.StringVar(value="FCFS")
        ttk.Combobox(g, textvariable=self.algo_var, state="readonly",
                     values=ALL_NAMES, width=12).pack(side="left", padx=4)
        ttk.Label(g, text="RR quantum q:").pack(side="left", padx=(8, 0))
        self.quantum = ttk.Entry(g, width=4)
        self.quantum.insert(0, "2")
        self.quantum.pack(side="left", padx=4)
        self.aging_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(g, text="Priority aging", variable=self.aging_var).pack(side="left", padx=6)
        self.realistic_var = tk.BooleanVar(value=False)
        ttk.Checkbutton(g, text="Realistic Kernel Mode (+1 cycle per preemption)",
                        variable=self.realistic_var).pack(side="left", padx=6)
        ttk.Button(g, text="RUN", command=self.on_run).pack(side="left", padx=8)
        ttk.Button(g, text="Compare all", command=self.on_compare).pack(side="left")

    def _build_status(self):
        f = ttk.LabelFrame(self, text=" Mainframe defenses ")
        f.pack(fill="x", padx=10, pady=4)
        ttk.Label(f, text="Firewall Trace:").grid(row=0, column=0, padx=4, pady=4)
        self.trace_bar = ttk.Progressbar(f, length=300, maximum=100,
                                         style="Trace.Horizontal.TProgressbar")
        self.trace_bar.grid(row=0, column=1, padx=4)
        self.trace_label = ttk.Label(f, text="-")
        self.trace_label.grid(row=0, column=2, padx=8)
        self.ice_label = ttk.Label(f, text="ICE: -")
        self.ice_label.grid(row=0, column=3, padx=8)
        self.rank_label = ttk.Label(f, text="Rank: -", foreground=ACCENT)
        self.rank_label.grid(row=0, column=4, padx=8)

    def _build_results(self):
        f = ttk.LabelFrame(self, text=" Results ")
        f.pack(fill="both", expand=True, padx=10, pady=(4, 10))
        cols = ("pid", "CT", "TAT", "WT", "RT")
        self.result_view = ttk.Treeview(f, columns=cols, show="headings", height=5)
        for c in cols:
            self.result_view.heading(c, text=c)
            self.result_view.column(c, width=120 if c != "pid" else 220)
        self.result_view.pack(fill="both", expand=True, padx=4, pady=4)
        self.avg_label = ttk.Label(f, text="")
        self.avg_label.pack(anchor="w", padx=6, pady=(0, 4))
        ttk.Label(f, text="Click a Gantt block for its Bottleneck Autopsy").pack(anchor="w", padx=6)
        self.canvas = tk.Canvas(f, height=180, bg="#111820", highlightthickness=0)
        self.canvas.pack(fill="x", padx=4, pady=4)
        self.canvas.bind("<Configure>", lambda e: self.draw_gantt())
        self.canvas.bind("<Button-1>", self.on_canvas_click)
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

    def on_advise(self):
        try:
            a = self.table.advice()
        except ValueError as e:
            messagebox.showerror("Co-Pilot", str(e))
            return
        messagebox.showinfo("AI Tactical Co-Pilot", "\n".join([a["message"]] + a["notes"]))

    def draw_gantt(self):
        """Draw self.gantt on the canvas (also called when the window is resized)."""
        c = self.canvas
        c.delete("all")
        self.rects = []
        if not self.gantt:
            return
        upto = self.stepper.t if self.stepper else None
        rects, ticks, height, labels = layout_gantt(self.gantt, max(c.winfo_width(), 400),
                                                    upto=upto)
        self.rects = rects
        c.config(height=height)
        for y, pid in labels:
            c.create_text(8, y, text=pid, anchor="w", fill=FG, font=("Consolas", 9))
        for r in rects:
            c.create_rectangle(r["x0"], r["y0"], r["x1"], r["y1"], fill=r["color"], outline=BG)
        for x, t in ticks:
            c.create_text(x, height - 12, text=str(t), fill="#8899aa", font=("Consolas", 8))

    def on_canvas_click(self, event):
        for r in self.rects:
            if r["x0"] <= event.x <= r["x1"] and r["y0"] <= event.y <= r["y1"]:
                if r["pid"] in ("IDLE", "CS"):
                    return
                a = self.table.autopsy(self.gantt, r["pid"])
                messagebox.showinfo("Bottleneck Autopsy", a["text"])
                return

    def on_compare(self):
        if not self.table.procs:
            messagebox.showerror("Cannot compare", "Add at least one script first")
            return
        q = self._quantum()
        if q is None:
            return
        results = compare_all(self.table.procs, extended=True, quantum=q)
        best = best_algorithms(results)
        lines = [f"{n:<12} Avg TAT {r['avg']['TAT']:6.2f}   Avg WT {r['avg']['WT']:6.2f}   "
                 f"Avg RT {r['avg']['RT']:6.2f}" + ("   <- best WT" if n in best else "")
                 for n, r in results.items()]
        messagebox.showinfo("Algorithm comparison (core + extended protocols)", "\n".join(lines))

    def _quantum(self):
        try:
            q = int(self.quantum.get())
            if q < 1:
                raise ValueError
            return q
        except ValueError:
            messagebox.showerror("Invalid input", "Time quantum must be a whole number >= 1")
            return None

    def on_run(self):
        q = self._quantum()
        if q is None:
            return
        try:
            self.gantt, rows, avg = self.table.run(
                self.algo_var.get(), quantum=q, aging=self.aging_var.get(),
                cs_cost=1 if self.realistic_var.get() else 0)
        except ValueError as e:
            messagebox.showerror("Cannot run", str(e))
            return
        self.result_view.delete(*self.result_view.get_children())
        for pid, r in rows.items():
            self.result_view.insert("", "end", values=(pid, r["CT"], r["TAT"], r["WT"], r["RT"]))
        self.avg_label.config(
            text=f"Avg TAT = {avg['TAT']:.2f}   Avg WT = {avg['WT']:.2f}   Avg RT = {avg['RT']:.2f}")
        self.show_score(self.table.score(self.gantt, avg))
        self.stepper = Stepper(self.table.procs, self.gantt)
        self.stepper.t = self.stepper.total  # show the whole run; Reset to step through it
        self.playing = False
        self.play_btn.config(text="Play")
        self.write_log(clear=True)
        self.refresh_stepper()

    def show_score(self, score):
        m = score["mission"]
        if m:
            self.trace_bar.config(value=m["trace"],
                                  style="Danger.Horizontal.TProgressbar" if m["trace"] >= 75
                                  else "Trace.Horizontal.TProgressbar")
            self.trace_label.config(text=f"{m['trace']}%")
            self.ice_label.config(text="ICE LOCKDOWN: " + ", ".join(m["ice"]) if m["ice"]
                                  else "ICE: clear")
        else:
            self.trace_bar.config(value=0)
            self.trace_label.config(text="(load a mission to play the trace/ICE game)")
            self.ice_label.config(text="ICE: -")
        r = score["rank"]
        self.rank_label.config(text=f"RANK {r['rank']}" + (f"  {r['badge']}" if r["badge"] else ""))
        if m:
            messagebox.showinfo("Mission result",
                                "BREACH SUCCESSFUL" if m["passed"] else
                                "MISSION FAILED: " + ("trace reached 100%. " if m["trace_failed"] else "")
                                + ("ICE lockdown on " + ", ".join(m["ice"]) if m["ice"] else ""))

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
