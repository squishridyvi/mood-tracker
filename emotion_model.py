from transformers import pipeline
from fastapi import FastAPI 
from pydantic import BaseModel
from fastapi.middleware.cors import CORSMiddleware
import sqlite3
from datetime import date 

# Loading the emotion analysis pipeline
emotion_analyzer = pipeline("text-classification", model="j-hartmann/emotion-english-distilroberta-base", top_k=None)

class Entry(BaseModel):
    text: str


def create_connection(db_file):
    con = sqlite3.connect(db_file)
    return con

# Creating a FastAPI app
app = FastAPI()


result = create_connection("mood.db")

result.execute("""
CREATE TABLE IF NOT EXISTS entries (
    id INTEGER PRIMARY KEY AUTOINCREMENT,
    date TEXT NOT NULL,
    mood TEXT NOT NULL,
    notes TEXT
)
    
"""
)

result.close()

app.add_middleware(
    CORSMiddleware,
    allow_origins=["http://127.0.0.1:5501"],
    allow_methods=["*"],
    allow_headers=["*"]
)

@app.post("/analyze-emotion")
def analyze_emotion(entry: Entry):
    scores = emotion_analyzer(entry.text)[0]
    top_mood = max(scores, key=lambda x: x['score'])["label"]
    ## opening a connection
    result = create_connection("mood.db")

    result.execute("""
    INSERT INTO entries (date, mood, notes) VALUES
        (?, ?, ?)
    """, (str(date.today()), top_mood, entry.text))

    result.commit()

    result.close()

    return scores

@app.get("/entries")
def get_entries():
    result = create_connection("mood.db")
    rows = result.execute("SELECT * FROM entries").fetchall()
    result.close()
    return rows