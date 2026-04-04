import sqlite3
import pandas as pd
from datetime import datetime

def init_db():
    conn = sqlite3.connect('ecotrack.db')
    cursor = conn.cursor()
    
    # Create users table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS users (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            username TEXT UNIQUE,
            password TEXT,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
        )
    ''')
    
    # Create carbon records table
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS carbon_records (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            user_id INTEGER,
            co2 REAL,
            distance REAL,
            transport TEXT,
            electricity REAL,
            food TEXT,
            waste REAL,
            created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP,
            FOREIGN KEY (user_id) REFERENCES users (id)
        )
    ''')
    
    conn.commit()
    conn.close()

def register_user(username, password):
    conn = sqlite3.connect('ecotrack.db')
    cursor = conn.cursor()
    
    try:
        cursor.execute("INSERT INTO users (username, password) VALUES (?, ?)", 
                      (username, password))
        conn.commit()
        return True, "User created!"
    except:
        return False, "Username exists!"
    finally:
        conn.close()

def login_user(username, password):
    conn = sqlite3.connect('ecotrack.db')
    cursor = conn.cursor()
    
    cursor.execute("SELECT id FROM users WHERE username=? AND password=?", 
                  (username, password))
    user = cursor.fetchone()
    conn.close()
    
    if user:
        return True, user[0]  # Return user_id
    return False, None

def save_carbon_record(user_id, co2, distance, transport, electricity, food, waste):
    conn = sqlite3.connect('ecotrack.db')
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO carbon_records (user_id, co2, distance, transport, electricity, food, waste)
        VALUES (?, ?, ?, ?, ?, ?, ?)
    ''', (user_id, co2, distance, transport, electricity, food, waste))
    
    conn.commit()
    conn.close()
    return True

def get_user_records(user_id):
    conn = sqlite3.connect('ecotrack.db')
    df = pd.read_sql_query("SELECT * FROM carbon_records WHERE user_id=? ORDER BY created_at DESC", 
                          conn, params=(user_id,))
    conn.close()
    return df

def get_stats(user_id):
    df = get_user_records(user_id)
    if df.empty:
        return {"avg": 0, "max": 0, "count": 0}
    return {
        "avg": round(df['co2'].mean(), 2),
        "max": round(df['co2'].max(), 2),
        "count": len(df)
    
