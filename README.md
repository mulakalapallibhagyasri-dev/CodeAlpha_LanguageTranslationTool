# CodeAlpha_LanguageTranslationTool

CodeAlpha AI Internship - Task 1: Language Translation Tool.

A Flask web app where you enter text, choose the source language (or auto-detect) and the target language, and get the translation instantly.

## Features
- Text input with character counter (5000 limit)
- Source language auto-detect, 100+ languages
- Swap languages button
- Copy button for the translation
- Text-to-speech (Listen) using the browser's built-in voices
- Clear error messages

## Tech
Python, Flask, deep-translator (Google Translate), HTML/CSS/JavaScript

## Run it
Windows: double-click `run.bat` (it creates the venv, installs requirements and starts the app).

Or manually:
```bash
python -m venv venv
venv\Scripts\activate        # Windows  (Mac/Linux: source venv/bin/activate)
pip install -r requirements.txt
python app.py
```
Open http://127.0.0.1:5000

## Structure
```
app.py              Flask server and /api/translate endpoint
templates/index.html
static/style.css
static/script.js
requirements.txt
```
