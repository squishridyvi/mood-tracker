import sqlite3

def create_connection(db_file):
    con = sqlite3.connect(db_file)
    return con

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

## smoke test 
result.execute("""
INSERT INTO entries (date, mood, notes) VALUES
    ('2023-01-01', 'Happy', 'Had a great day!')
""")

result.commit()

rows = result.execute("SELECT * FROM entries")
print(rows.fetchall())