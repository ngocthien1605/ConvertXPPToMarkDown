from fastapi import FastAPI, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
from parser import parse_ax_object
from typing import List
import logging

app = FastAPI()

MAX_FILE_SIZE = 10 * 1024 * 1024  # 10MB limit

origins = [
    "http://localhost:5173",
    "http://127.0.0.1:5173",
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

@app.get("/")
def read_root():
    return {
        "status": "Online",
        "message": "X++ to Markdown Converter API is running.",
        "docs_url": "http://localhost:8000/docs",
        "frontend_url": "http://localhost:5173"
    }

@app.post("/upload")
async def upload_files(files: List[UploadFile] = File(...)):
    results = []
    for file in files:
        # Validate file extension
        if not file.filename.lower().endswith('.xml'):
            results.append({
                "filename": file.filename,
                "status": "Error",
                "markdown": "Error: Only XML files are accepted."
            })
            continue

        try:
            content = await file.read()

            # Check file size
            if len(content) > MAX_FILE_SIZE:
                results.append({
                    "filename": file.filename,
                    "status": "Error",
                    "markdown": f"Error: File exceeds maximum size of {MAX_FILE_SIZE // (1024*1024)}MB."
                })
                continue

            # Try multiple encodings
            xml_content = None
            for encoding in ['utf-8', 'utf-16', 'latin-1']:
                try:
                    xml_content = content.decode(encoding)
                    break
                except UnicodeDecodeError:
                    continue

            if xml_content is None:
                results.append({
                    "filename": file.filename,
                    "status": "Error",
                    "markdown": "Error: Could not decode file. Unsupported encoding."
                })
                continue

            result = parse_ax_object(xml_content)

            results.append({
                "filename": file.filename,
                "status": "Converted" if result.success else "Error",
                "markdown": result.markdown
            })
        except Exception as e:
            logger.error(f"Error processing {file.filename}: {e}")
            results.append({
                "filename": file.filename,
                "status": "Error",
                "markdown": f"Error processing file: {str(e)}"
            })

    return results

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
