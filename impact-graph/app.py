import json
import os
from urllib.request import Request, urlopen

from fastapi import FastAPI, HTTPException
from fastapi.responses import HTMLResponse
from pydantic import BaseModel, Field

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


class Question(BaseModel):
    question: str = Field(min_length=1, max_length=400)


@app.post("/api/interpret")
def interpret(body: Question):
    """Ollama selects an intent only. Retrieve every fact from validated paths."""
    from graph import parse, report

    try:
        sensor, expected = parse(body.question)
    except ValueError as exc:
        raise HTTPException(422, str(exc)) from exc
    categories = {
        "tools": "feeds",
        "lines": "serves",
        "lots": "schedules",
        "products": "produces",
        "documents": "requires",
        "all": "all",
        "unsupported": "unsupported",
    }
    kinds = list(categories)
    payload = dict(
        model=os.getenv("MODEL", "qwen2.5:0.5b"),
        stream=False,
        options={"temperature": 0},
        format={
            "type": "object",
            "properties": {"intent": {"type": "string", "enum": kinds}},
            "required": ["intent"],
        },
        raw=True,
        prompt='Extract category as JSON.\nWhich tools use PT-09?\n{"intent":"tools"}\nWhich lots use FT-12?\n{"intent":"lots"}\nWhich documents use PT-09?\n{"intent":"documents"}\nWhich lines use PT-09?\n{"intent":"lines"}\nWhich products use FT-12?\n{"intent":"products"}\nWhat depends on PT-09?\n{"intent":"all"}\n'
        + body.question.strip()
        + "\n",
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
    intent = categories.get(intent) if isinstance(intent, str) else None
    if intent != expected:
        raise HTTPException(
            422, "Model disagreed with the question category. Use the standard search."
        )
    found = report(sensor, intent, bool(os.getenv("NEO4J_URI")))
    names = sorted({p[-1]["b"] for p in found})
    return dict(
        sensor=sensor,
        kind=intent,
        paths=found,
        answer=f"{sensor} links to {len(names)} review items — " + ", ".join(names),
    )
