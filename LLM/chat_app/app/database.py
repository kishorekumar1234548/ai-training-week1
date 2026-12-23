import os
from pathlib import Path

import psycopg2
from dotenv import load_dotenv


# Load database configuration from LLM/.env.database
BASE_DIR = Path(__file__).resolve().parents[2]
load_dotenv(BASE_DIR / ".env.database", override=True)


def get_connection():
    try:
        conn = psycopg2.connect(
            host=os.getenv("DB_HOST", "localhost"),
            database=os.getenv("DB_NAME", "llm_project"),
            user=os.getenv("DB_USER", "postgres"),
            password=os.getenv("DB_PASSWORD") or os.getenv("DB_PASSWD"),
            port=os.getenv("DB_PORT", "5432")
        )
        return conn

    except Exception as e:
        print("Database connection error:", e)
        return None


def create_tables():
    conn = get_connection()

    if conn is None:
        return False

    try:
        cur = conn.cursor()

        # Create sessions table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS sessions (
                id SERIAL PRIMARY KEY,
                title VARCHAR(200) DEFAULT 'New Chat',
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        # Add title column if the table already exists
        cur.execute("""
            ALTER TABLE sessions
            ADD COLUMN IF NOT EXISTS title VARCHAR(200) DEFAULT 'New Chat'
        """)

        # Create messages table
        cur.execute("""
            CREATE TABLE IF NOT EXISTS messages (
                id SERIAL PRIMARY KEY,
                session_id INTEGER REFERENCES sessions(id)
                    ON DELETE CASCADE,
                role VARCHAR(20) NOT NULL,
                content TEXT NOT NULL,
                tokens INTEGER DEFAULT 0,
                created_at TIMESTAMP DEFAULT CURRENT_TIMESTAMP
            )
        """)

        conn.commit()
        cur.close()

        print("Database tables created successfully!")
        return True

    except Exception as e:
        conn.rollback()
        print("Table creation error:", e)
        return False

    finally:
        conn.close()