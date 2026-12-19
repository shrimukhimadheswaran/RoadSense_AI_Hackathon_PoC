import pytest
from fastapi.testclient import TestClient
from backend.app import main

@pytest.fixture
def client(tmp_path, monkeypatch):
    db=tmp_path/"isolated-test.db"
    monkeypatch.setattr(main,"DB_PATH",str(db))
    main.init_db()
    with TestClient(main.app) as c:
        yield c

def test_health_and_seed_counts(client):
    assert client.get("/health").json()["status"]=="ok"
    overview=client.get("/api/overview").json()
    assert len(overview["segments"])>=20
    assert len(overview["hazards"])>=30
    assert len(overview["routes"])>=5
    assert len(overview["weather_scenarios"])>=10
    assert len(overview["surface_scenarios"])>=10
    assert len(overview["journey_samples"])>=10

def test_recommendation_respects_speed_limit_and_explains_factors(client):
    r=client.post("/api/recommendation",json={"speed_limit":80,"curvature":"sharp","surface":"dry","weather":"clear","visibility_m":1200,"severity":4,"distance_m":350,"current_speed":70})
    assert r.status_code==200
    body=r.json()
    assert 15<=body["advisory_speed"]<=80
    assert body["advisory_speed"]<80
    assert body["risk_level"] in {"low","moderate","high","critical"}
    assert body["factors"] and body["explanation"]
    assert body["preparation_distance_m"]>0

def test_horizon_is_ranked_and_respects_range(client):
    r=client.get("/api/hazards/horizon?route_id=R1&distance_km=2")
    assert r.status_code==200
    hazards=r.json()["hazards"]
    assert hazards
    assert all(h["distance_m"]<=2000 for h in hazards)
    assert hazards==sorted(hazards,key=lambda h:(-h["severity"],h["distance_m"]))

def test_route_comparison_has_five_routes(client):
    routes=client.get("/api/routes").json()["routes"]
    assert len(routes)==5
    assert all("safety_score" in route and "hazard_count" in route for route in routes)
    analytics=client.get("/api/analytics")
    assert analytics.status_code==200
    assert analytics.json()["segment_count"]==20
    assert analytics.json()["hazard_count"]>=30

def test_report_pending_verification_and_sqlite_persistence(client,tmp_path,monkeypatch):
    payload={"type":"Pothole","location":"Demo bend","severity":4,"description":"Large damaged patch near the synthetic bend.","image_name":"sample.png","image_data":"data:image/png;base64,iVBORw0KGgoAAAANSUhEUgAAAAEAAAABCAQAAAC1HAwCAAAAC0lEQVR42mP8/x8AAwMCAO+nmAAAAABJRU5ErkJggg=="}
    created=client.post("/api/reports",json=payload)
    assert created.status_code==201
    report=created.json(); assert report["status"]=="Pending" and report["image_attached"] is True
    assert client.get("/api/reports").json()[0]["status"]=="Pending"
    assert client.get("/api/reports").json()[0]["image_attached"] is True
    verified=client.patch(f"/api/reports/{report['id']}/status?status=Verified")
    assert verified.status_code==200 and verified.json()["status"]=="Verified"
    # Reopen the same SQLite file through a new test client and assert the record persists.
    with TestClient(main.app) as reopened:
        assert reopened.get("/api/reports").json()[0]["status"]=="Verified"

def test_simulation_journey_saved_and_csv_exported(client):
    r=client.post("/api/journeys",json={"route_id":"R1","score":88,"warnings":2,"adjustments":1,"events":[{"type":"Speed adjustment"}]})
    assert r.status_code==201
    journey_id=r.json()["id"]
    csv=client.get(f"/api/journeys/{journey_id}/export.csv")
    assert csv.status_code==200 and "score_simulated" in csv.text and "88" in csv.text
    assert client.get("/api/analytics").json()["journeys"]
