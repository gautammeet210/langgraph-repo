import os, shutil
from fastapi import FastAPI, UploadFile, File, Header, HTTPException, Depends
from pydantic import BaseModel
from lnggrph import graph
import uuid


BASE_DIR = os.path.dirname(os.path.abspath(__file__))
UPLOAD_DIR = os.path.join(BASE_DIR, "uploads")
os.makedirs(UPLOAD_DIR, exist_ok=True)

app = FastAPI(title="Langgraph Agent")
API_KEY = "Langgraph Agent" 

class Querypayload(BaseModel):
    file_path: str = ""   # optional, so web search works without a file
    question: str
    route: str = ""       # set by each page; empty means auto-route

def verify_key(x_api_key: str = Header(default=None)):
    if x_api_key != API_KEY:
        raise HTTPException(401, "Invalid or missing API key.")
    return True

@app.get("/health")
def health():
    return {"status": "ok"}

@app.post("/upload")
def upload_file(file: UploadFile = File(...), authorized: bool = Depends(verify_key)):
    ext = os.path.splitext(file.filename)[1].lower()
    if ext not in (".pdf", ".docx", ".txt", ".md", ".json", ".csv", ".xlsx", ".xls", ".sql"):
        raise HTTPException(400, "File type not allowed.")
    file_path = os.path.join(UPLOAD_DIR, f"{uuid.uuid4().hex}{ext}")
    with open(file_path, "wb") as f:
        shutil.copyfileobj(file.file, f)
    return {"file_path": file_path}

@app.post("/chat")
def chat(data: Querypayload, authorized: bool = Depends(verify_key)):
    state = {"file_path": data.file_path, "question": data.question, "answer": ""}
    try:
        answer = graph.invoke(state)
        return {"answer": answer["answer"]}
    except Exception as e:
        raise HTTPException(500, detail=str(e))

if __name__ == "__main__":
    import uvicorn
    uvicorn.run("api:app", host="127.0.0.1", port=8000, reload=True)
