import os
import tempfile
from fastapi import FastAPI, HTTPException, UploadFile, File
from fastapi.middleware.cors import CORSMiddleware
import speech_recognition as sr
from database import get_db_connection

app = FastAPI()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

recognizer = sr.Recognizer()


@app.post("/transcribe-audio")
async def transcribe_audio(audio: UploadFile = File(...), language: str = "en-US"):
    suffix = os.path.splitext(audio.filename or "audio.wav")[1] or ".wav"
    with tempfile.NamedTemporaryFile(delete=False, suffix=suffix) as tmp:
        tmp.write(await audio.read())
        tmp_path = tmp.name

    try:
        with sr.AudioFile(tmp_path) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language=language)
        return {"text": text}
    except sr.UnknownValueError:
        return {"text": ""}
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))
    finally:
        if os.path.exists(tmp_path):
            os.remove(tmp_path)


@app.post("/transcription")
def create_transcription(original_text: str, language: str = "en-US"):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "INSERT INTO transcriptions (original_text, language) VALUES (%s, %s)",
            (original_text, language),
        )
        conn.commit()
        new_id = cursor.lastrowid
        cursor.execute(
            "SELECT id, original_text, language, created_at FROM transcriptions WHERE id = %s",
            (new_id,),
        )
        row = cursor.fetchone()
        return {"transcription": row}
    finally:
        cursor.close()
        conn.close()


@app.get("/transcriptions")
def list_transcriptions():
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "SELECT id, original_text, language, created_at FROM transcriptions ORDER BY id DESC"
        )
        rows = cursor.fetchall()
        return {"transcriptions": rows}
    finally:
        cursor.close()
        conn.close()


@app.put("/transcriptions/{transcription_id}")
def update_transcription(transcription_id: int, original_text: str, language: str = "en-US"):
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    try:
        cursor.execute(
            "UPDATE transcriptions SET original_text = %s, language = %s WHERE id = %s",
            (original_text, language, transcription_id),
        )
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Transcription not found")
        cursor.execute(
            "SELECT id, original_text, language, created_at FROM transcriptions WHERE id = %s",
            (transcription_id,),
        )
        row = cursor.fetchone()
        return {"transcription": row}
    finally:
        cursor.close()
        conn.close()


@app.delete("/transcriptions/{transcription_id}")
def delete_transcription(transcription_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    try:
        cursor.execute("DELETE FROM transcriptions WHERE id = %s", (transcription_id,))
        conn.commit()
        if cursor.rowcount == 0:
            raise HTTPException(status_code=404, detail="Transcription not found")
        return {"deleted": True, "id": transcription_id}
    finally:
        cursor.close()
        conn.close()