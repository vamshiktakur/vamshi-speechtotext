import io
import traceback
from contextlib import asynccontextmanager
from fastapi import FastAPI, File, UploadFile, HTTPException, Query
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
import speech_recognition as sr
from database import get_db_connection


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


@asynccontextmanager
async def lifespan(app: FastAPI):
    try:
        init_db()
        print("Database initialized successfully.")
    except Exception as e:
        print("Database startup warning:", repr(e))
    yield


app = FastAPI(title="Speech-to-Text API", lifespan=lifespan)

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)


@app.exception_handler(Exception)
async def global_exception_handler(request, exc):
    traceback.print_exc()
    return JSONResponse(
        status_code=500,
        content={"detail": f"Server error: {str(exc)}"},
        headers={"Access-Control-Allow-Origin": "*"},
    )


@app.get("/")
def root():
    return {"status": "ok", "message": "Speech-to-Text API is running"}


@app.get("/health")
def health_check():
    try:
        init_db()
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT 1")
        cursor.fetchone()
        cursor.close()
        conn.close()
        return {"status": "ok", "database": "connected"}
    except Exception as e:
        return JSONResponse(
            status_code=500,
            content={"status": "error", "database": str(e)},
            headers={"Access-Control-Allow-Origin": "*"},
        )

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
async def transcribe_audio(
    audio: UploadFile = File(...),
    language: str = Query("en-US"),
):
    recognizer = sr.Recognizer()
    audio_bytes = await audio.read()
    try:
        with sr.AudioFile(io.BytesIO(audio_bytes)) as source:
            audio_data = recognizer.record(source)
        text = recognizer.recognize_google(audio_data, language=language)
        return {"text": text}
    except sr.UnknownValueError:
        return {"text": ""}
    except sr.RequestError as e:
        raise HTTPException(status_code=502, detail=f"Speech service unavailable: {str(e)}")
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Audio processing error: {str(e)}")


@app.post("/transcription")
@app.post("/transcriptions")
def create_transcription(
    original_text: str = Query(...),
    language: str = Query("en-US"),
):
    init_db()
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
    init_db()
    conn = get_db_connection()
    cursor = conn.cursor(dictionary=True)
    cursor.execute(
        "SELECT id, original_text, language, DATE_FORMAT(created_at, '%Y-%m-%d %H:%i:%s') AS created_at "
        "FROM transcriptions ORDER BY id DESC"
    )
    rows = cursor.fetchall()
    cursor.close()
    conn.close()
    return {"transcriptions": rows}


@app.put("/transcriptions/{item_id}")
@app.put("/transcription/{item_id}")
def update_transcription(
    item_id: int,
    original_text: str = Query(...),
    language: str = Query("en-US"),
):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute(
        "UPDATE transcriptions SET original_text = %s, language = %s WHERE id = %s",
        (original_text, language, item_id),
    )
    conn.commit()
    updated = cursor.rowcount
    cursor.close()
    conn.close()
    if updated == 0:
        raise HTTPException(status_code=404, detail="Transcription not found")
    return {"id": item_id, "original_text": original_text, "language": language}


@app.delete("/transcriptions/{item_id}")
@app.delete("/transcription/{item_id}")
def delete_transcription(item_id: int):
    conn = get_db_connection()
    cursor = conn.cursor()
    cursor.execute("DELETE FROM transcriptions WHERE id = %s", (item_id,))
    conn.commit()
    deleted = cursor.rowcount
    cursor.close()
    conn.close()
    if deleted == 0:
        raise HTTPException(status_code=404, detail="Transcription not found")
    return {"deleted": item_id}