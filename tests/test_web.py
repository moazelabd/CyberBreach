import pytest
from web.app import app

PROCS = [{"pid": "A", "arrival": "0", "burst": "5", "priority": "3"},
         {"pid": "B", "arrival": "1", "burst": "1", "priority": "1"}]


@pytest.fixture()
def client():
    return app.test_client()


def test_index_and_meta(client):
    assert client.get("/").status_code == 200
    assert client.get("/simulator").status_code == 200
    m = client.get("/api/meta").get_json()
    assert "SRTF" in m["algorithms"] and "dual_hazard" in m["presets"]
    assert m["presets"]["dual_hazard"]["mission"]["ice_limit"] == 2


def test_run_matches_python_engine(client):
    r = client.post("/api/run", json={"procs": PROCS, "algorithm": "SRTF"}).get_json()
    assert r["gantt"][0] == ["A", 0, 1] and r["rows"]["B"]["WT"] == 0
    assert r["rank"]["rank"] == "S" and r["mission"] is None


def test_run_with_mission_and_options(client):
    meta = client.get("/api/meta").get_json()
    procs = meta["presets"]["dual_hazard"]["procs"]
    r = client.post("/api/run", json={"procs": procs, "algorithm": "SRTF", "mission": "dual_hazard",
                                      "realistic": True}).get_json()
    assert r["mission"]["ice"] == ["Anti_Trace.py"] and any(g[0] == "CS" for g in r["gantt"])


def test_run_validation_errors(client):
    bad = [{"pid": "A", "arrival": "0", "burst": "0"}]
    r = client.post("/api/run", json={"procs": bad, "algorithm": "FCFS"})
    assert r.status_code == 400 and "burst" in r.get_json()["error"]
    assert client.post("/api/run", json={"procs": [], "algorithm": "FCFS"}).status_code == 400
    assert client.post("/api/run", json={"procs": PROCS, "algorithm": "NOPE"}).status_code == 400
    dup = PROCS + [PROCS[0]]
    assert client.post("/api/run", json={"procs": dup, "algorithm": "FCFS"}).status_code == 400
    assert client.post("/api/run", data="not json", content_type="text/plain").status_code == 400


def test_compare_with_extended(client):
    r = client.post("/api/compare", json={"procs": PROCS, "extended": True}).get_json()
    assert set(r["results"]) >= {"FCFS", "MLFQ"} and r["best"]


def test_game_round_and_judge(client):
    r = client.get("/api/round?wave=2&seed=7").get_json()
    assert r["procs"] and "FCFS" in r["options"]
    assert client.get("/api/round?wave=2&seed=7").get_json() == r      # seeded => repeatable
    j = client.post("/api/judge", json={"procs": r["procs"], "choice": "SJF", "wave": 2}).get_json()
    assert j["verdict"] in ("perfect", "ok", "bad") and j["best"] and j["gantt"]
    best = j["best"][0]
    assert client.post("/api/judge", json={"procs": r["procs"], "choice": best, "wave": 2}
                       ).get_json()["verdict"] == "perfect"
    assert client.post("/api/judge", json={"procs": r["procs"], "choice": "NOPE"}).status_code == 400
    h = client.post("/api/judge", json={"procs": r["procs"], "choice": "FCFS", "hint": True}).get_json()
    assert h["recommended"]
    assert client.get("/game").status_code == 200


def test_run_auto_reports_chosen_algorithm():
    c = app.test_client()
    procs = [{"pid": "A", "arrival": 0, "burst": 8, "priority": 2}, {"pid": "B", "arrival": 1, "burst": 2, "priority": 1}]
    d = c.post("/api/run", json={"procs": procs, "algorithm": "Auto (Best)"}).get_json()
    assert d["chosen"] in ("FCFS", "SJF", "SRTF", "Priority") and d["avg"]["WT"] >= 0
