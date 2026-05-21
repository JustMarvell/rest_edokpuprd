import subprocess
from fastapi import HTTPException

result = subprocess.run(["uvicorn", "api:app", "--host", "0.0.0.0", "--port", "8009"], capture_output=True, text=True, timeout=60)

if result.returncode != 0:
    raise HTTPException(500, result.stderr)