# RoadSense AI — Architecture and design

## Product architecture

- **Frontend:** React + TypeScript + Vite + Tailwind CSS, Leaflet/OpenStreetMap, Recharts and Lucide React. Single-page workspace with Dashboard, Routes, Simulator, Report Hazard, Analytics, Admin and Settings panels.
- **Backend:** FastAPI REST service (`backend/app`) with Pydantic contracts, a modular configurable rule-based recommendation engine, route scoring, event-based simulation and CSV report export.
- **Persistence:** SQLite initialized from JSON/CSV demo assets on first run. User hazard reports and journey records persist across local restarts. Deployments using ephemeral filesystems should set `DATABASE_URL` to a persistent mounted SQLite path; use a managed SQL adapter in environments without volumes.
- **Data:** reproducible, clearly labeled synthetic road segments, routes, hazards, weather and surface scenarios. No paid API keys or live vehicle/GPS feed.
- **Development:** Vite on 3000; FastAPI on 8000; Vite proxies `/api` to the API. Production Docker image builds the frontend and serves the built SPA and API from FastAPI.

## Design

The requested dark navy / professional blue safety console guides the choice. Alternatives considered: **(A)** mission-control night navigation console (0.06); **(B)** bright civic open-data atlas (0.05); **(C)** minimalist mobile-first driving companion (0.04). Chosen: A.

- **Design movement:** Night-driving mission-control instrumentation, borrowing clarity from aviation and transport operations without implying certified systems.
- **Core principles:** situational awareness first; explain each advisory; high contrast and restrained use of urgency colors; keep controls usable at a glance.
- **Color philosophy:** ink navy anchors long-session comfort; electric blue marks navigation and interaction; green, amber, orange and red are reserved for progressively urgent states.
- **Layout paradigm:** compact fixed rail, broad map-and-horizon cockpit, stacked right-side decision panels; responsive collapse into a single-column route.
- **Signature elements:** live-trip top strip; colored predictive hazard timeline; confidence and safety-buffer meters.
- **Interaction philosophy:** obvious simulation controls, persistent active-nav state, immediate feedback, accessible labels, no hidden major actions.
- **Animation:** short 160–220ms panel/selection transitions; subtle map-position transition and pulsing only for imminent alert; respect reduced-motion preferences.
- **Typography:** Inter for product UI with tabular numerals for speeds/distances; compact uppercase section labels; clear 24–30px page title, 13–15px body.
- **Brand essence:** an explainable road-awareness companion for drivers and hackathon evaluators; clear, prepared, cautious.
- **Brand voice:** direct, calm, specific. Examples: “Curve ahead · 350 m”; “Ease down before the entry.”
- **Wordmark & logo:** compass/radar mark with a curved road trace and a single forward marker, paired with the RoadSense AI name.
- **Signature brand color:** signal cyan `#36C8F4`.

## Deployment

`Dockerfile` builds the Vite application then launches FastAPI on `$PORT` (default 3000), serving `/api/*` and the SPA. Render-compatible `render.yaml` is included as an optional persistent-disk deployment example. A static-host + Python API split is documented in `DEPLOYMENT_GUIDE.txt`. Set `DATABASE_URL` to a persistent SQLite file path for a mounted disk. Deployment is not performed by this project build; add actual service and public URL after publishing.
