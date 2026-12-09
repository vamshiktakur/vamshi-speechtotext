import io
import os
from fastapi import FastAPI, File, UploadFile, HTTPException
from fastapi.middleware.cors import CORSMiddleware
import speech_recognition as sr
from database import get_db_connection

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

def init_db():
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        """
        CREATE TABLE IF NOT EXISTS transcriptions (
            id INT AUTO_INCREMENT PRIMARY KEY,
            original_text TEXT NOT NULL,
            language VARCHAR(20) DEFAULT 'en-US',
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
        """
    )
    conn.commit()
    cursor.close()
    conn.close()

@app.on_event("startup")
def on_startup():
    try:
        init_db()
    except Exception as e:
        print("Database startup warning:", e)

@app.get("/")
def root():
    return {"status": "ok", "message": "Speech-to-Text API is running"}

@app.post("/transcribe-audio")
async def transcribe_audio(audio: UploadFile = File(...), language: str = "en-US"):
    recognizer = sr.Recognizer()
    audio_bytes = await audio.read()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language=language)
        return {"text": text}
    except sr.UnknownValueError:
        return {"text": ""}
    except Exception as e:
        raise HTTPException(status_code=400, detail=str(e))

@app.post("/transcription")
@app.post("/transcriptions")
def create_transcription(original_text: str, language: str = "en-US"):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "INSERT INTO transcriptions (original_text, language) VALUES (%s, %s)",
        (original_text, language),
    )
    conn.commit()
    new_id = cursor.lastrowid
    cursor.close()
    conn.close()
    return {"id": new_id, "original_text": original_text, "language": language}

@app.get("/transcriptions")
def get_transcriptions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute("SELECT * FROM transcriptions ORDER BY id DESC")
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"transcriptions": rows}

@app.put("/transcriptions/{item_id}")
@app.put("/transcription/{item_id}")
def update_transcription(item_id: int, original_text: str, language: str = "en-US"):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE transcriptions SET original_text = %s, language = %s WHERE id = %s",
        (original_text, language, item_id),
    )
    conn.commit()
    cursor.close()
    conn.close()
    return {"id": item_id, "original_text": original_text, "language": language}

@app.delete("/transcriptions/{item_id}")
@app.delete("/transcription/{item_id}")
def delete_transcription(item_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transcriptions WHERE id = %s", (item_id,))
    conn.commit()
    cursor.close()
    conn.close()
    return {"deleted": item_id}
