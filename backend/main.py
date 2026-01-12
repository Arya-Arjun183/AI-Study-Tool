from fastapi import FastAPI, Depends, UploadFile, File, HTTPException, status
from fastapi.middleware.cors import CORSMiddleware
from fastapi.security import OAuth2PasswordRequestForm
from sqlmodel import Session, select
from database import engine, get_session
from models import User, Note
from auth import authenticate_user, create_access_token, get_current_user, get_password_hash
from ml import summarize_text, generate_questions
from utils import extract_text_from_file
import shutil
import uuid

app = FastAPI(title="Study Pack API")

# Allow the frontend dev server (Vite) to call this API during development.
# For local development we permit the common dev origins; narrow this in prod.
app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://localhost:5173", "http://127.0.0.1:5173"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

@app.on_event("startup")
def on_startup():
    # create database
    from models import SQLModel
    SQLModel.metadata.create_all(engine)

@app.post('/register')
def register(username: str, password: str):
    with Session(engine) as session:
        user = session.exec(select(User).where(User.username == username)).first()
        if user:
            raise HTTPException(status_code=400, detail="Username already exists")
        hashed = get_password_hash(password)
        user = User(username=username, hashed_password=hashed)
        session.add(user)
        session.commit()
        session.refresh(user)
        return {"id": user.id, "username": user.username}

@app.post('/token')
def login_for_access_token(form_data: OAuth2PasswordRequestForm = Depends()):
    user = authenticate_user(form_data.username, form_data.password)
    if not user:
        raise HTTPException(status_code=401, detail="Incorrect username or password")
    token = create_access_token({"sub": user.username})
    return {"access_token": token, "token_type": "bearer"}

@app.post('/upload')
def upload_file(file: UploadFile = File(...), current_user: User = Depends(get_current_user)):
    # Basic validation
    if file.content_type not in ("application/pdf", "text/plain"):
        raise HTTPException(status_code=400, detail="Only PDF or plain text files are supported")

    raw_text = extract_text_from_file(file)
    if not raw_text or raw_text.strip() == "":
        raise HTTPException(status_code=400, detail="No extractable text found in file")

    # Create note record
    note = Note(user_id=current_user.id, original_filename=file.filename, raw_text=raw_text)
    with Session(engine) as session:
        session.add(note)
        session.commit()
        session.refresh(note)

    # Run ML inference (synchronous for MVP)
    summary = summarize_text(raw_text)
    questions = generate_questions(raw_text)

    # Save outputs
    with Session(engine) as session:
        note = session.get(Note, note.id)
        note.summary = summary
        note.questions = "\n".join(questions)
        session.add(note)
        session.commit()
        session.refresh(note)

    return {"id": note.id, "summary": summary, "questions": questions}

@app.get('/study_packs')
def list_packs(current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        notes = session.exec(select(Note).where(Note.user_id == current_user.id).order_by(Note.created_at.desc())).all()
        return notes

@app.get('/study_packs/{note_id}')
def get_pack(note_id: int, current_user: User = Depends(get_current_user)):
    with Session(engine) as session:
        note = session.get(Note, note_id)
        if not note or note.user_id != current_user.id:
            raise HTTPException(status_code=404, detail="Not found")
        return note
