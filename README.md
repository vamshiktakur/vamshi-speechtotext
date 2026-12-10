# VoiceScript AI – Speech to Text Application

## Project Overview
**VoiceScript AI** is a full-stack Speech-to-Text web application that converts spoken audio into real-time text transcriptions with full CRUD (Create, Read, Update, Delete) history management. Built with a **FastAPI** backend, **SQLite** database, and a responsive **HTML/CSS/JavaScript** frontend.

## Key Features
- **Real-Time Speech Recognition:** Instant voice-to-text transcription directly from the browser microphone using the Web Speech API.
- **Multi-Language Support:** Supports English (`en-US`), Hindi (`hi-IN`), and Kannada (`kn-IN`).
- **Full CRUD History:** Save, view, edit, and delete past transcriptions stored persistently in SQLite.
- **RESTful API Architecture:** Clean, documented FastAPI endpoints (`/transcriptions`) with Pydantic validation.

## Tech Stack
- **Frontend:** HTML5, CSS3, Vanilla JavaScript, Web Speech API
- **Backend:** Python, FastAPI, Uvicorn, Pydantic
- **Database:** SQLite3

## Project Structure
```text
vamshi-speechtotext/
├── backend/
│   └── main.py          # FastAPI REST API and SQLite database logic
├── frontend/
│   └── index.html       # Responsive Speech-to-Text CRUD interface
├── .env.example         # Environment configuration template
├── .gitignore           # Ignored files and folders
├── requirements.txt     # Python dependencies
└── README.md            # Project documentation
```

## Local Setup & Execution
1. Clone the repository: `git clone https://github.com`
2. Start the backend: `cd backend && uvicorn main:app --reload --port 8000`
3. Open `frontend/index.html` in your browser.

## Author
**Vamshi KT** – [@vamshiktakur](https://github.com)
