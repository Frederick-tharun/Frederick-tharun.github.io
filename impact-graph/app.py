from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from graph import ROOT, ask, sensors

app = FastAPI(title="Impact Graph", docs_url="/api/docs")


@app.get("/")
def home():
    return HTMLResponse(
        (ROOT / "docs/index.html")
        .read_text()
        .replace(
            "<!--LOCAL-->", '<button id="ai" type="button">Ask local Ollama</button>'
        )
    )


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


from urllib.request import Request, urlopen
import json, os
from pydantic import BaseModel, Field


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)


@app.post("/api/interpret")
def interpret(body: Question):
    """Ollama selects an intent only. Retrieve every fact from validated paths."""
    from graph import report
    import re

    ids = re.findall(r"\b[a-z]{2}-\d+\b", body.question.lower())
    if len(set(ids)) != 1 or "Sensor " + ids[0].upper() not in sensors:
        raise HTTPException(422, "Include a single known sensor ID.")
    sensor = "Sensor " + ids[0].upper()
    kinds = [
        "feeds",
        "serves",
        "schedules",
        "produces",
        "requires",
        "all",
        "unsupported",
    ]
    payload = dict(
        model=os.getenv("MODEL", "llama3.2"),
        stream=False,
        options={"temperature": 0},
        format={
            "type": "object",
            "properties": {"intent": {"type": "string", "enum": kinds}},
            "required": ["intent"],
        },
        prompt="Classify the requested downstream entity. feeds = machines, serves = production lines, schedules = wafer lots or batches, produces = MEMS products, requires = quality documents, all = overall change impact, unsupported = unrelated or unsafe decisions. Question: "
        + body.question,
    )
    try:
        req = Request(
            "http://127.0.0.1:11434/api/generate",
            data=json.dumps(payload).encode(),
            headers={"Content-Type": "application/json"},
        )
        with urlopen(req, timeout=60) as response:
            intent = json.loads(json.load(response)["response"])["intent"]
    except (OSError, ValueError, TypeError, KeyError) as exc:
        raise HTTPException(
            503, "Local Ollama unavailable or returned invalid JSON. Check your model."
        ) from exc
    if intent not in kinds[:-1]:
        raise HTTPException(422, "Ask about dependencies of a sensor.")
    found = report(sensor, intent, bool(os.getenv("NEO4J_URI")))
    names = sorted({p[-1]["b"] for p in found})
    return dict(
        sensor=sensor,
        kind=intent,
        paths=found,
        answer=f"{sensor} links to {len(names)} review items — " + ", ".join(names),
    )
