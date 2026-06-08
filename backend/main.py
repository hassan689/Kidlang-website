from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field

from runner import run_kidlang, KIDLANG_PATH

app = FastAPI(title="Kidlang API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_methods=["POST", "GET"],
    allow_headers=["*"],
)

# Reject absurdly large payloads early.
MAX_CODE_LENGTH = 20_000


class CodeRequest(BaseModel):
    code: str = Field(default="", max_length=MAX_CODE_LENGTH)


@app.get("/health")
def health():
    return {"status": "ok", "kidlang_path": str(KIDLANG_PATH)}


@app.post("/run")
def run_code(request: CodeRequest):
    output, error = run_kidlang(request.code)
    return {"output": output, "error": error}
