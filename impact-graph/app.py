from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from graph import ROOT, ask, sensors

app = FastAPI(title="Impact Graph", docs_url="/api/docs")


@app.get("/")
def home():
    return FileResponse(ROOT / "docs/index.html")


@app.get("/api/sensors")
def catalog():
    return sensors


@app.get("/api/ask")
def answer(q: str):
    try:
        result = ask(q)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    return {"review": sorted({p[-1]["b"] for p in result}), "paths": result}
