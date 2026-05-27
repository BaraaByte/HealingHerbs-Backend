@echo off
REM Startup script for Flask backend on Windows

REM Activate virtual environment
call venv\Scripts\activate

REM Install dependencies
pip install -r requirements.txt

REM Create/upgrade database
python -c "from app import create_app, db; app = create_app(); db.create_all()"

REM Run the Flask application
python run.py
