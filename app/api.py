from fastapi import FastAPI, Header, HTTPException
from fastapi.responses import FileResponse
from pydantic import BaseModel, Field
from pathlib import Path
from app.answer import answer

app = FastAPI(title="PolicyPal")
ROOT = Path(__file__).resolve().parents[1]
# Demo only: anyone can send either name. Use single sign-on in production
USERS = {"demo-employee": {"all"}, "demo-hr":{"all","hr"}}
class Ask(BaseModel):
    question: str = Field(min_length=3, max_length=500)

@app.get("/")
def home():
    return FileResponse(ROOT / "static" / "index.html")

@app.post("/ask")
def ask(body: Ask, x_user: str = Header()):
    if x_user not in USERS:
        raise HTTPException(status_code=401, detail="Unknown user")
    return answer(body.question, USERS[x_user])
