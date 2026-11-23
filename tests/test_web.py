import pytest
from web.app import app

PROCS = [{"pid": "A", "arrival": "0", "burst": "5", "priority": "3"},
         {"pid": "B", "arrival": "1", "burst": "1", "priority": "1"}]


@pytest.fixture()
def client():
    return app.test_client()


def test_index_and_meta(client):
    assert client.get("/").status_code == 200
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
    assert client.post("/api/run", json={"procs": PROCS, "algorithm": "RR", "quantum": "x"}).status_code == 400
    dup = PROCS + [PROCS[0]]
    assert client.post("/api/run", json={"procs": dup, "algorithm": "FCFS"}).status_code == 400
    assert client.post("/api/run", data="not json", content_type="text/plain").status_code == 400


def test_compare_with_extended(client):
    r = client.post("/api/compare", json={"procs": PROCS, "extended": True}).get_json()
    assert set(r["results"]) >= {"FCFS", "RR", "MLFQ", "HRRN"} and r["best"]


def test_puzzle_endpoint(client):
    ok = client.post("/api/puzzle", json={"level": 1, "decoys": [
        {"arrival": 2, "burst": 2}, {"arrival": 3, "burst": 2}]}).get_json()
    assert ok["success"] is True
    assert client.post("/api/puzzle", json={"level": 9}).status_code == 400
    assert client.post("/api/puzzle", json={"level": 1, "decoys": [{"arrival": "x", "burst": 1}]}).status_code == 400
