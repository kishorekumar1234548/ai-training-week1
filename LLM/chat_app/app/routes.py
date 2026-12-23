import uuid

from fastapi import APIRouter, Depends, HTTPException

from app.database import get_connection
from app.auth import verify_api_key
from app.schemas import SessionCreate, SessionResponse, MessageCreate, MessageResponse


router = APIRouter()


@router.post("/sessions", response_model=SessionResponse)
def create_session(
    data: SessionCreate,
    api_key: str = Depends(verify_api_key)
):
    conn = get_connection()

    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor()

        new_session_id = str(uuid.uuid4())

        cur.execute(
            """
            INSERT INTO sessions (session_id, title)
            VALUES (%s, %s)
            RETURNING id, title
            """,
            (new_session_id, data.title)
        )

        row = cur.fetchone()
        conn.commit()

        return {
            "id": row[0],
            "title": row[1]
        }

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()


@router.post(
    "/sessions/{session_id}/messages",
    response_model=MessageResponse
)
def add_message(
    session_id: int,
    data: MessageCreate,
    api_key: str = Depends(verify_api_key)
):
    conn = get_connection()

    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM sessions WHERE id = %s",
            (session_id,)
        )

        if cur.fetchone() is None:
            raise HTTPException(status_code=404, detail="Session not found")

        cur.execute(
            """
            INSERT INTO messages (session_id, role, content, tokens)
            VALUES (%s, %s, %s, %s)
            RETURNING id, session_id, role, content, tokens
            """,
            (
                session_id,
                data.role,
                data.content,
                len(data.content.split())
            )
        )

        row = cur.fetchone()
        conn.commit()

        return {
            "id": row[0],
            "session_id": row[1],
            "role": row[2],
            "content": row[3],
            "tokens": row[4]
        }

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()


@router.get(
    "/sessions/{session_id}/messages",
    response_model=list[MessageResponse]
)
def get_messages(
    session_id: int,
    limit: int = 10,
    api_key: str = Depends(verify_api_key)
):
    if limit < 1 or limit > 100:
        raise HTTPException(status_code=400, detail="Limit must be between 1 and 100")

    conn = get_connection()

    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor()

        cur.execute(
            "SELECT id FROM sessions WHERE id = %s",
            (session_id,)
        )

        if cur.fetchone() is None:
            raise HTTPException(status_code=404, detail="Session not found")

        cur.execute(
            """
            SELECT id, session_id, role, content, tokens
            FROM (
                SELECT id, session_id, role, content, tokens, created_at
                FROM messages
                WHERE session_id = %s::text
                ORDER BY created_at DESC, id DESC
                LIMIT %s
            ) recent
            ORDER BY created_at ASC, id ASC
            """,
            (session_id, limit)
        )

        rows = cur.fetchall()

        return [
            {
                "id": row[0],
                "session_id": row[1],
                "role": row[2],
                "content": row[3],
                "tokens": row[4]
            }
            for row in rows
        ]

    finally:
        conn.close()


@router.delete("/sessions/{session_id}")
def delete_session(
    session_id: int,
    api_key: str = Depends(verify_api_key)
):
    conn = get_connection()

    if conn is None:
        raise HTTPException(status_code=500, detail="Database connection failed")

    try:
        cur = conn.cursor()

        cur.execute(
            "DELETE FROM sessions WHERE id = %s RETURNING id",
            (session_id,)
        )

        deleted = cur.fetchone()

        if deleted is None:
            raise HTTPException(status_code=404, detail="Session not found")

        conn.commit()

        return {"message": "Session deleted successfully"}

    except HTTPException:
        conn.rollback()
        raise

    except Exception as e:
        conn.rollback()
        raise HTTPException(status_code=500, detail=str(e))

    finally:
        conn.close()