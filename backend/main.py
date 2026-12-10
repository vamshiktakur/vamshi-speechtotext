import sqlite3
from datetime import datetime
from typing import List, Optional
from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel

DB_PATH = "transcriptions.db"


def get_connection():
    conn = sqlite3.connect(DB_PATH)
    conn.row_factory = sqlite3.Row
    return conn


def init_db():
    conn = get_connection()
    conn.execute(
        """
        CREATE TABLE IF NOT EXISTS transcriptions (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            text TEXT NOT NULL,
            language TEXT DEFAULT 'en-US',
            created_at TEXT NOT NULL
        )
        """
    )
    conn.commit()
    conn.close()


init_db()


class TranscriptionCreate(BaseModel):
    text: str
    language: Optional[str] = "en-US"


class TranscriptionUpdate(BaseModel):
    text: str


class TranscriptionResponse(BaseModel):
    id: int
    text: str
    language: str
    created_at: str


app = FastAPI(title="VoiceScript AI - Speech to Text API")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.get("/")
def root():
    return {"status": "ok", "message": "VoiceScript AI Backend Running"}


@app.get("/transcriptions", response_model=List[TranscriptionResponse])
def get_transcriptions():
    conn = get_connection()
    rows = conn.execute("SELECT * FROM transcriptions ORDER BY id DESC").fetchall()
    conn.close()
    return [dict(row) for row in rows]


@app.post("/transcriptions", response_model=TranscriptionResponse)
def create_transcription(item: TranscriptionCreate):
    if not item.text.strip():
        raise HTTPException(status_code=400, detail="Transcription text cannot be empty")
    created_at = datetime.utcnow().isoformat()
    conn = get_connection()
    cursor = conn.execute(
        "INSERT INTO transcriptions (text, language, created_at) VALUES (?, ?, ?)",
        (item.text.strip(), item.language or "en-US", created_at),
    )
    new_id = cursor.lastrowid
    conn.commit()
    row = conn.execute("SELECT * FROM transcriptions WHERE id = ?", (new_id,)).fetchone()
    conn.close()
    return dict(row)


@app.put("/transcriptions/{item_id}", response_model=TranscriptionResponse)
def update_transcription(item_id: int, item: TranscriptionUpdate):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM transcriptions WHERE id = ?", (item_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Transcription not found")
    conn.execute("UPDATE transcriptions SET text = ? WHERE id = ?", (item.text.strip(), item_id))
    conn.commit()
    row = conn.execute("SELECT * FROM transcriptions WHERE id = ?", (item_id,)).fetchone()
    conn.close()
    return dict(row)


@app.delete("/transcriptions/{item_id}")
def delete_transcription(item_id: int):
    conn = get_connection()
    existing = conn.execute("SELECT * FROM transcriptions WHERE id = ?", (item_id,)).fetchone()
    if not existing:
        conn.close()
        raise HTTPException(status_code=404, detail="Transcription not found")
    conn.execute("DELETE FROM transcriptions WHERE id = ?", (item_id,))
    conn.commit()
    conn.close()
    return {"message": "Deleted successfully"}