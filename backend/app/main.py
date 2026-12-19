from __future__ import annotations
import csv, io, json, os, sqlite3
from datetime import datetime, timezone
from pathlib import Path
from typing import Literal
from fastapi import FastAPI, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import StreamingResponse
from pydantic import BaseModel, Field
from .engine import recommend_speed

ROOT = Path(__file__).resolve().parents[2]
DATA = ROOT / "data"
DB_URL = os.getenv("DATABASE_URL", str(ROOT / "roadsense.db"))
if DB_URL.startswith(("mysql://", "mysql+", "postgres://", "postgresql://")):
    DB_URL = str(ROOT / "roadsense.db")
DB_PATH = DB_URL.removeprefix("sqlite:///") if DB_URL.startswith("sqlite:///") else DB_URL
if not Path(DB_PATH).is_absolute(): DB_PATH = str(ROOT / DB_PATH)
Path(DB_PATH).parent.mkdir(parents=True, exist_ok=True)
app = FastAPI(title="RoadSense AI API", version="1.0.0", description="Simulated, explainable road-safety PoC. Not for live driving decisions.")
app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])


def conn():
    c = sqlite3.connect(DB_PATH)
    c.row_factory = sqlite3.Row
    return c


def init_db():
    with conn() as c:
        c.execute("CREATE TABLE IF NOT EXISTS reports (id INTEGER PRIMARY KEY AUTOINCREMENT, type TEXT NOT NULL, location TEXT NOT NULL, severity INTEGER NOT NULL, description TEXT NOT NULL, reporter_type TEXT NOT NULL, latitude REAL, longitude REAL, status TEXT NOT NULL DEFAULT 'Pending', created_at TEXT NOT NULL, image_name TEXT, image_data TEXT)")
        columns={row[1] for row in c.execute("PRAGMA table_info(reports)")}
        if "image_data" not in columns: c.execute("ALTER TABLE reports ADD COLUMN image_data TEXT")
        c.execute("CREATE TABLE IF NOT EXISTS journeys (id INTEGER PRIMARY KEY AUTOINCREMENT, route_id TEXT, score INTEGER, warnings INTEGER, adjustments INTEGER, events_json TEXT, created_at TEXT NOT NULL)")
        c.commit()


init_db()

def load(name):
    return json.loads((DATA / name).read_text())

class RecommendRequest(BaseModel):
    speed_limit: int = Field(ge=10, le=160)
    curvature: str = "straight"
    surface: str = "dry"
    weather: str = "clear"
    visibility_m: int = Field(default=1000, ge=0, le=20000)
    construction: bool = False
    severity: int = Field(default=1, ge=0, le=5)
    distance_m: int = Field(default=2000, ge=0, le=100000)
    road_type: str = "rural road"
    current_speed: float = Field(default=60, ge=0, le=250)

class ReportRequest(BaseModel):
    type: str = Field(min_length=2, max_length=60)
    location: str = Field(min_length=2, max_length=160)
    severity: int = Field(ge=1, le=5)
    description: str = Field(min_length=5, max_length=1200)
    reporter_type: str = "Community driver"
    latitude: float | None = Field(default=None, ge=-90, le=90)
    longitude: float | None = Field(default=None, ge=-180, le=180)
    image_name: str | None = None
    image_data: str | None = Field(default=None, max_length=1400000)

class JourneyRequest(BaseModel):
    route_id: str
    score: int = Field(ge=0, le=100)
    warnings: int = Field(ge=0)
    adjustments: int = Field(ge=0)
    events: list[dict] = Field(default_factory=list)

@app.get("/health")
def health(): return {"status":"ok", "service":"RoadSense AI", "mode":"simulated"}

@app.get("/api/overview")
def overview():
    reports = list_reports()
    hazards = load("hazards.json")
    return {"segments":load("road_segments.json"), "hazards":hazards, "routes":load("routes.json"), "weather_scenarios":load("weather_scenarios.json"), "surface_scenarios":load("surface_scenarios.json"), "journey_samples":load("journeys.json"), "reports":reports, "notice":"Synthetic demo data; not live or official road information."}

@app.post("/api/recommendation")
def recommendation(payload: RecommendRequest): return recommend_speed(**payload.model_dump())

@app.get("/api/routes")
def routes(): return {"routes":load("routes.json")}

@app.get("/api/hazards/horizon")
def hazard_horizon(route_id: str = "R1", distance_km: float = Query(2, ge=.5, le=20), progress_km: float = Query(0, ge=0)):
    routes=load("routes.json")
    route=next((r for r in routes if r["id"]==route_id), routes[0])
    horizon=distance_km
    items=[]
    for h in load("hazards.json"):
        if route_id not in h.get("route_ids",[]): continue
        remaining=round(h["distance_km"]-progress_km,2)
        if 0 <= remaining <= horizon:
            items.append({**h,"distance_m":int(remaining*1000),"confidence_label":"Predefined demo record"})
    with conn() as c:
        rows=c.execute("SELECT * FROM reports WHERE status='Verified'").fetchall()
    for row in rows:
        if row["latitude"] is not None and row["longitude"] is not None:
            items.append({"id":f"report-{row['id']}","type":row["type"],"severity":row["severity"],"distance_km":None,"distance_m":None,"lat":row["latitude"],"lon":row["longitude"],"route_ids":[],"confidence_label":"Community report · verified by demo admin","status":"Verified"})
    items.sort(key=lambda h:(-int(h.get("severity",1)),h.get("distance_m",999999)))
    return {"route":{"id":route["id"],"name":route["name"]},"horizon_km":horizon,"hazards":items,"count":len(items)}

@app.get("/api/reports")
def list_reports():
    with conn() as c: rows=c.execute("SELECT * FROM reports ORDER BY created_at DESC").fetchall()
    return [{k:r[k] for k in ("id","type","location","severity","description","reporter_type","latitude","longitude","status","created_at","image_name")} | {"image_attached":bool(r["image_data"])} for r in rows]

@app.post("/api/reports", status_code=201)
def create_report(req: ReportRequest):
    with conn() as c:
        cur=c.execute("INSERT INTO reports(type,location,severity,description,reporter_type,latitude,longitude,status,created_at,image_name,image_data) VALUES(?,?,?,?,?,?,?,'Pending',?,?,?)",(req.type,req.location,req.severity,req.description,req.reporter_type,req.latitude,req.longitude,datetime.now(timezone.utc).isoformat(),req.image_name,req.image_data))
        c.commit(); row=c.execute("SELECT * FROM reports WHERE id=?",(cur.lastrowid,)).fetchone()
    return {k:row[k] for k in ("id","type","location","severity","description","reporter_type","latitude","longitude","status","created_at","image_name")} | {"image_attached":bool(row["image_data"])}

@app.patch("/api/reports/{report_id}/status")
def verify_report(report_id:int, status:Literal["Pending","Verified","Rejected"]):
    with conn() as c:
        cur=c.execute("UPDATE reports SET status=? WHERE id=?",(status,report_id)); c.commit()
        if not cur.rowcount: raise HTTPException(404,"Report not found")
        row=c.execute("SELECT * FROM reports WHERE id=?",(report_id,)).fetchone()
        return {k:row[k] for k in ("id","type","location","severity","description","reporter_type","latitude","longitude","status","created_at","image_name")} | {"image_attached":bool(row["image_data"])}

@app.get("/api/analytics")
def analytics():
    hazards=load("hazards.json"); routes=load("routes.json"); reports=list_reports()
    with conn() as c: journeys=[dict(r) for r in c.execute("SELECT * FROM journeys ORDER BY created_at DESC").fetchall()]
    kinds={}
    for h in hazards: kinds[h["type"]]=kinds.get(h["type"],0)+1
    return {"segment_count":20,"hazard_count":len(hazards),"verified_count":sum(h.get("verified",False) for h in hazards)+sum(r["status"]=="Verified" for r in reports),"pending_count":sum(r["status"]=="Pending" for r in reports),"risk_sections":sum(h["severity"]>=4 for h in hazards),"hazard_types":[{"name":k,"count":v} for k,v in sorted(kinds.items(),key=lambda x:-x[1])],"routes":routes,"journeys":journeys,"sample_journey_count":10,"warnings":sum(int(j["warnings"]) for j in journeys),"adjustments":sum(int(j["adjustments"]) for j in journeys)}

@app.post("/api/journeys",status_code=201)
def save_journey(req:JourneyRequest):
    with conn() as c:
        cur=c.execute("INSERT INTO journeys(route_id,score,warnings,adjustments,events_json,created_at) VALUES(?,?,?,?,?,?)",(req.route_id,req.score,req.warnings,req.adjustments,json.dumps(req.events),datetime.now(timezone.utc).isoformat())); c.commit()
        return {"id":cur.lastrowid,"route_id":req.route_id,"score":req.score,"warnings":req.warnings,"adjustments":req.adjustments,"created_at":c.execute("SELECT created_at FROM journeys WHERE id=?",(cur.lastrowid,)).fetchone()[0]}

@app.get("/api/journeys/{journey_id}/export.csv")
def export_journey(journey_id:int):
    with conn() as c: row=c.execute("SELECT * FROM journeys WHERE id=?",(journey_id,)).fetchone()
    if not row: raise HTTPException(404,"Journey not found")
    out=io.StringIO(); w=csv.writer(out); w.writerow(["route_id","score_simulated","warnings","appropriate_adjustments","created_at","events_json"]); w.writerow([row["route_id"],row["score"],row["warnings"],row["adjustments"],row["created_at"],row["events_json"]]); out.seek(0)
    return StreamingResponse(iter([out.getvalue()]),media_type="text/csv",headers={"Content-Disposition":f"attachment; filename=roadsense-journey-{journey_id}.csv"})
