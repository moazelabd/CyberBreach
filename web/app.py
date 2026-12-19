"""Companion website: a small Flask app that runs the SAME Python scheduler as the desktop GUI."""
from flask import Flask, jsonify, request, send_from_directory

from scheduler import Process, compute_metrics, averages
from scheduler.engine import run_algorithm, ALL_NAMES
from scheduler.compare import compare_all, best_algorithms, AUTO, pick_best
from scheduler.game import evaluate, grade, advise, autopsy
from scheduler.presets import PRESETS, MISSIONS
from scheduler.input import parse_process
from scheduler.rounds import make_round_full, judge, hint, options_for, ICE_LIMIT, OBJECTIVES
import os

app = Flask(__name__, static_folder=os.path.join(os.path.dirname(__file__), "static"))


def _procs(data):
    items = data.get("procs")
    if not isinstance(items, list) or not items:
        raise ValueError("Add at least one script first")
    procs = []
    for it in items:
        p = parse_process(it.get("pid", ""), it.get("arrival", ""), it.get("burst", ""),
                          it.get("priority", "5"))
        if any(x.pid == p.pid for x in procs):
            raise ValueError(f"A script named '{p.pid}' already exists")
        procs.append(p)
    return procs


def _int(data, key, default, low):
    try:
        v = int(data.get(key, default))
    except (TypeError, ValueError):
        raise ValueError(f"{key} must be a whole number")
    if v < low:
        raise ValueError(f"{key} must be >= {low}")
    return v


def _error(e):
    return jsonify({"error": str(e)}), 400


@app.get("/")
def home():
    return send_from_directory(app.static_folder, "home.html")


@app.get("/simulator")
def index():
    return send_from_directory(app.static_folder, "index.html")


@app.get("/game")
def game():
    return send_from_directory(app.static_folder, "game.html")


@app.get("/api/round")
def new_round():
    try:
        wave = _int(request.args, "wave", 1, 1)
        seed = request.args.get("seed")
        r = make_round_full(wave, seed)
    except ValueError as e:
        return _error(e)
    return jsonify({"procs": [vars(p) for p in r["procs"]], "options": options_for(wave),
                    "ice_limit": ICE_LIMIT,
                    "objective": {"key": r["objective"], **OBJECTIVES[r["objective"]]}})


@app.post("/api/judge")
def judge_round():
    data = request.get_json(silent=True) or {}
    try:
        procs = _procs(data)
        wave, obj = _int(data, "wave", 1, 1), data.get("objective", "wt")
        out = judge(procs, data.get("choice", ""), wave, obj)
        if data.get("hint"):
            out = hint(procs, wave, obj)
    except ValueError as e:
        return _error(e)
    return jsonify(out)


@app.get("/api/meta")
def meta():
    return jsonify({
        "algorithms": [AUTO] + ALL_NAMES,
        "presets": {k: {"title": v[0], "mission": MISSIONS.get(k),
                        "procs": [vars(p) for p in v[1]]} for k, v in PRESETS.items()},
    })


@app.post("/api/run")
def run():
    data = request.get_json(silent=True) or {}
    try:
        procs = _procs(data)
        name = data.get("algorithm", "FCFS")
        aging, cs = bool(data.get("aging")), 1 if data.get("realistic") else 0
        if name == AUTO:
            name = pick_best(procs, aging=aging, cs_cost=cs, mission=MISSIONS.get(data.get("mission")))
        gantt = run_algorithm(name, procs, aging=aging, cs_cost=cs)
    except ValueError as e:
        return _error(e)
    rows = compute_metrics(procs, gantt)
    avg = averages(rows)
    out = {"chosen": name, "gantt": gantt, "rows": rows, "avg": avg, "rank": grade(procs, avg["WT"]),
           "advice": advise(procs), "autopsy": autopsy(procs, gantt=gantt), "mission": None}
    mission = MISSIONS.get(data.get("mission"))
    if mission:
        out["mission"] = evaluate(procs, gantt, mission["wt_limit"], mission["ice_limit"])
    return jsonify(out)


@app.post("/api/compare")
def compare():
    data = request.get_json(silent=True) or {}
    try:
        procs = _procs(data)
        results = compare_all(procs, extended=bool(data.get("extended")))
    except ValueError as e:
        return _error(e)
    return jsonify({"results": {n: {"avg": r["avg"], "gantt": r["gantt"]} for n, r in results.items()},
                    "best": best_algorithms(results)})


if __name__ == "__main__":
    app.run(debug=False)
