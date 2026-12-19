# Product requirements — RoadSense AI

## Must deliver

A functional, responsive road-safety PoC with React/TypeScript/Vite and a Python/FastAPI REST backend; Leaflet/OpenStreetMap; Recharts analytics; Pydantic validation; SQLite report persistence; synthetic JSON/CSV sample data; and setup/deployment instructions.

The application exposes an interactive route map, vehicle speed/limit/advisory, hazard horizon and timeline, weather/road context, contextual speed explanation and contributing factors, preparation-buffer assessment, route comparison with explainable scores, hazard reports with pending/verified/rejected admin workflow, simulated driver safety score, deduplicated Web Speech alerts, journey simulator and downloadable reports, analytics and settings/offline sample-data mode.

The synthetic data inventory must include at least 20 road segments, 30 hazards, 5 routes, 10 weather conditions, 10 road conditions and 10 journey examples. All user-facing samples must be labeled simulated.

## Safety and integrity

Recommendations are configurable educational heuristics, never exceed the selected applicable official speed limit, and are not certified or legally approved. Route scores do not mean a route is safe. Unverified reports remain pending and are not promoted to confirmed hazards. Driver scores measure simulation only, never real-world fitness or insurance suitability. Buffer timing is illustrative, not braking/collision avoidance. No fabricated live deployment or test claims.

## Quality and delivery

Build the full source tree, sample API responses, automated backend tests, route manifest, `.env.example`, `.gitignore`, `README.txt` with the exact requested eight sections, `DEPLOYMENT_GUIDE.txt`, architecture diagram, test report, and `RoadSense_AI_Hackathon_PoC.zip`. Run frontend production build, backend tests, representative API/integration/persistence checks, and smoke HTTP checks; describe any unverified browser-only behaviors. Include a deployment configuration with persistent-storage guidance; deployment itself is not implied.
