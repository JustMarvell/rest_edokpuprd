# api.py
from fastapi import FastAPI, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel
import subprocess, json, uuid, os
from pathlib import Path

app = FastAPI()
BASE = Path(__file__).parent.parent
RESULT_DIR = BASE / "storage/app/cached_result"
RESULT_DIR.mkdir(parents=True, exist_ok=True)

class GenerateRequest(BaseModel):
    script_name: str
    template_filename: str
    output_filename: str
    context: dict

@app.post("/generate")
def generate(req: GenerateRequest):
    script = BASE / "scripts" / req.script_name
    if not script.exists():
        raise HTTPException(400, f"Script not found: {req.script_name}")

    result = subprocess.run(
        ["python3", str(script),
         "--template", req.template_filename,
         "--output-filename", req.output_filename,
         "--context", json.dumps(req.context)],
        capture_output=True, text=True, timeout=60
    )

    if result.returncode != 0:
        raise HTTPException(500, result.stderr)

    out_path = RESULT_DIR / req.output_filename
    if not out_path.exists():
        raise HTTPException(500, "Output file not found after generation")

    return FileResponse(
        str(out_path),
        media_type="application/octet-stream",
        filename=req.output_filename
    )

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="0.0.0.0", port=8011, reload=False)