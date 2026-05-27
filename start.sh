#!/bin/bash
# Startup script for Flask backend

# Activate virtual environment
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install -r requirements.txt

# Create/upgrade database
python -c "from app import create_app, db; app = create_app(); db.create_all()"

# Run the Flask application
python run.py
