# Multilingual Speech-to-Text Web Application

A full-stack Speech-to-Text web application built with **FastAPI**, **MySQL**, and **HTML/CSS/JavaScript**. Users can record audio in the browser, transcribe speech across multiple languages (English, Hindi, Kannada), and manage saved transcription history with full **CRUD** operations.

---

## Features

- **Browser Audio Capture**: Records microphone input directly in the browser and encodes it as 16kHz mono `.wav` audio without requiring server-side `ffmpeg`.
- **Multilingual Speech Recognition**: Supports English (`en-US`), Hindi (`hi-IN`), and Kannada (`kn-IN`) transcription via FastAPI and Python `SpeechRecognition`.
- **Full CRUD Dashboard**:
  - **Create**: Save new transcriptions to MySQL.
  - **Read**: View saved transcription history ordered by latest entries.
  - **Update**: Edit existing transcriptions and language tags inline.
  - **Delete**: Remove unwanted transcriptions from the database.

---

## Tech Stack

- **Backend**: Python, FastAPI, Uvicorn, `SpeechRecognition`, `mysql-connector-python`
- **Database**: MySQL
- **Frontend**: HTML5, CSS3, Vanilla JavaScript (Web Audio API & Fetch API)

---

## Project Structure

```text
speech-to-text/
├── backend/
│   ├── main.py              # FastAPI endpoints for audio transcription & CRUD
│   ├── database.py          # MySQL connection helper
│   ├── requirements.txt     # Python dependencies (optional)
│   └── .env                 # Local database credentials (ignored by Git)
├── frontend/
│   └── index.html           # Web UI for recording, transcribing, and CRUD history
├── .gitignore
└── README.md