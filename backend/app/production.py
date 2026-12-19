from pathlib import Path
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from .main import app

DIST=Path(__file__).resolve().parents[2]/"dist"
if DIST.exists():
    app.mount("/assets",StaticFiles(directory=DIST/"assets"),name="assets")
    @app.get("/",include_in_schema=False)
    def index(): return FileResponse(DIST/"index.html")
    @app.get("/{path:path}",include_in_schema=False)
    def spa(path:str):
        candidate=DIST/path
        if candidate.is_file(): return FileResponse(candidate)
        return FileResponse(DIST/"index.html")
