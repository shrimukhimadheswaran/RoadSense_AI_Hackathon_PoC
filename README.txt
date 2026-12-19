1. Theme and Problem
RoadSense AI addresses the road-safety challenge of drivers encountering unexpected curves, surface damage, construction, poor visibility, and abrupt speed changes on rural roads and highways. A driver needs useful advance context rather than learning about a hazard at the last moment. This hackathon prototype demonstrates contextual awareness using simulated data; it is not a certified navigation or speed-control system.

2. Solution Overview
RoadSense AI is an explainable road-safety cockpit for drivers, road-safety teams, and hackathon evaluators. The application combines an interactive map, an upcoming-hazard horizon, context-aware advisory speed, route comparison, report/verification workflow, voice and visual alerts, a driving simulator, simulated safety score, trip export, analytics, and settings. It can demonstrate the workflows without GPS, vehicle hardware, paid APIs, or a live weather provider. All recommendation and score outputs are prototype-only.

3. How It Works
The React/TypeScript/Vite client reads REST endpoints from the Python FastAPI application. Pydantic validates requests. A transparent Python rule model starts from the supplied official speed limit and applies documented additive adjustment factors for curvature, surface, weather, visibility, construction, hazard severity, and distance. Its final advisory is bounded so it never exceeds that limit. The response includes factors, risk, action, explanation, priority, and an illustrative preparation distance. The horizon filters synthetic hazards by route and configurable look-ahead distance. Route summaries compare generated distance, time, hazard burden, works, visibility index, and a comparative prototype score. Hazard submissions are written to SQLite as Pending; demo administrators can mark them Verified or Rejected. Only verified community reports are included in the separate verified-report feed. The simulator advances synthetic journey state and saves route, score, warnings, adjustments, and events. A report can be exported as CSV; the browser print action can save a PDF. Seed assets are JSON and CSV under `data/`; user reports and journey records are SQLite rows.

4. Setup and Run
Prerequisites: Node.js 20+ (22 recommended), Corepack/pnpm 10, Python 3.11+ (3.12 recommended), and Git. Internet is needed for package installation and the OpenStreetMap map tiles; the core synthetic route dataset and simulation run locally after install.

From the project root:

  corepack enable
  corepack pnpm install
  python3 -m venv .venv
  source .venv/bin/activate        (Windows PowerShell: .venv\\Scripts\\Activate.ps1)
  python -m pip install -r requirements.txt
  python backend/generate_data.py

Terminal 1, start the API:

  export DATABASE_URL=./backend/roadsense.db     (Windows PowerShell: $env:DATABASE_URL='./backend/roadsense.db')
  uvicorn backend.app.main:app --reload --port 8000

Terminal 2, start the Vite client:

  corepack pnpm dev

Open http://localhost:3000. Vite forwards `/api` requests to localhost:8000. Open Simulator, choose a route from Compare Routes, press Start Journey, change the simulated pace or advance the segment, then finish to view/download the report. Submit a hazard from Report Hazard and use Admin to verify it. Use the voice control to enable browser speech when supported. The print/save-PDF action uses the browser's print dialog.

Troubleshooting: if the dashboard reports an API error, check that the backend terminal is active on port 8000 and restart Vite after changing the proxy. If Leaflet shows blank tiles, check internet access and browser network policy; the demo road geometry still exists locally but map tiles are remote OpenStreetMap tiles. If browser voice is silent, confirm the browser supports `speechSynthesis`, the tab is not muted, and the voice-alert switch is on. If install scripts or versions differ, use the committed pnpm-lock.yaml with `corepack pnpm install --frozen-lockfile`. Delete only a throwaway development SQLite file to reset local reports; copy it before destructive changes.

5. Data or Components
Frontend: React, TypeScript, Vite, Tailwind CSS, React-Leaflet/Leaflet, OpenStreetMap tile service, Recharts, Lucide React, browser Web Speech API. Backend: Python, FastAPI, Pydantic, SQLite, pytest, Uvicorn. REST endpoints include `/health`, `/api/overview`, `/api/recommendation`, `/api/routes`, `/api/hazards/horizon`, `/api/reports`, `/api/reports/{id}/status`, `/api/analytics`, `/api/journeys`, and `/api/journeys/{id}/export.csv`.

`data/road_segments.json` and CSV contain 20 records with demo coordinates, road type, speed limit, curvature, surface, visibility, weather, and construction. `data/hazards.json` and CSV contain 30 synthetic hazards with type, severity, coordinates, route, distance, and condition factors. `data/routes.json` contains 5 routes; `data/weather_scenarios.json` and `data/surface_scenarios.json` contain 10 each; `data/journeys.json` contains 10 synthetic journey examples. Dataset creation is deterministic in `backend/generate_data.py`. User-submitted reports and completed journeys persist in SQLite. No live road or weather source, paid key, physical hardware, or statistically validated prediction is used. Map tiles are an external OpenStreetMap service and require internet. There is no external API cost in the core demo; hosting, persistent storage, and domain costs depend on the provider/selected plan and may not remain free. No paid product subscription is required for the source code.

6. Results
Implemented and tested outcomes are recorded in `TEST_REPORT.txt` after running the build and automated tests. The automated backend suite checks synthetic data counts, API health, recommendation ceiling and explanation, ranked horizon, route comparison, pending-to-verified report handling and SQLite persistence, journey persistence, and CSV export. Sample scenario: 80 km/h official limit with an upcoming sharp curve and severity 4 hazard yields an advisory at or below 80 km/h, factors and an explanation, with an urgent/high-level risk as calculated from prototype coefficients. The exact output is documented in the test results. Known limits: no production identity or role-based admin authentication; the admin panel is a demo workflow; coordinates/routes/hazards are simulated, not authoritative; no GPS, live weather, verified road feed, vehicle data, braking physics, or ML; report image is limited to a small user-uploaded image stored in SQLite; remote OSM tiles can be unavailable; Web Speech depends on browser support. Do not rely on this system while driving.

7. Demo and Pitch Links
Public website URL: [ADD AFTER DEPLOYMENT — no public deployment is claimed]
Demo video URL: [ADD AFTER RECORDING/UPLOAD]
Pitch deck URL: [ADD AFTER CREATION/UPLOAD]
Project repository URL: [ADD AFTER REPOSITORY PUBLICATION]

8. Team
Team name: [TrafficX]
Team members: [SHRIMUKHI M, NABIHA T, SRIMATHI G, PRABHAVATHI S]
Developer roles: [SHRIMUKHI M – Frontend Developer, NABIHA T – Backend Developer, SRIMATHI G – AI and Speed Recommendation Engine Developer, PRABHAVATHI S – UI/UX Designer and Testing Engineer]
Project contributions: [The team collaboratively develops RoadSense AI, including application design, frontend development, backend implementation, contextual speed recommendation logic, road hazard analysis, user interface development, testing, and project documentation.]
