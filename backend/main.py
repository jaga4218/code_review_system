from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import tempfile
import subprocess
import re
import os
import sys

app = FastAPI(
    title="CodeGuardian AI",
    description="AI-Powered Code Quality Analyzer",
    version="1.0.0"
)

# Enable CORS for React frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def home():
    return {
        "message": "Welcome to CodeGuardian AI",
        "status": "running"
    }


@app.post("/analyze")
async def analyze_code(file: UploadFile = File(...)):
    # Validate file type
    if not file.filename.endswith(".py"):
        raise HTTPException(
            status_code=400,
            detail="Only Python (.py) files are allowed"
        )

    temp_path = None

    try:
        # Create temporary file
        with tempfile.NamedTemporaryFile(
            delete=False,
            suffix=".py"
        ) as temp_file:
            content = await file.read()
            temp_file.write(content)
            temp_path = temp_file.name

        # Run pylint using current Python environment
        result = subprocess.run(
            [
                sys.executable,
                "-m",
                "pylint",
                temp_path,
                "--score=y"
            ],
            capture_output=True,
            text=True
        )

        output = result.stdout + result.stderr

        print("\n========== PYLINT OUTPUT ==========")
        print(output)
        print("===================================\n")

        # Extract score
        score_match = re.search(
            r"rated at (-?\d+\.?\d*)/10",
            output
        )

        quality_score = (
            float(score_match.group(1))
            if score_match
            else 0.0
        )

        # Extract issues
        issues = []

        for line in output.splitlines():
            if re.search(
                r":[0-9]+:[0-9]+: [CRWEF][0-9]{4}:",
                line
            ):
                issues.append(line.strip())

        return {
            "filename": file.filename,
            "analysis": {
                "quality_score": f"{quality_score:.2f}",
                "issues": issues
            }
        }

    except Exception as e:
        print("ERROR:", str(e))

        raise HTTPException(
            status_code=500,
            detail=str(e)
        )

    finally:
        if temp_path and os.path.exists(temp_path):
            os.remove(temp_path)