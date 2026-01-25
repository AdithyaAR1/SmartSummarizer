from db.database import get_connection


def save_document(document_id: str, user_id: str, filename: str, text: str):
    conn = get_connection()
    conn.row_factory = None
    cursor = conn.cursor()

    cursor.execute(
        """
        INSERT INTO documents (document_id, user_id, filename, text)
        VALUES (?, ?, ?, ?)
        """,
        (document_id, user_id, filename, text)
    )

    conn.commit()
    conn.close()


def get_document(document_id: str, user_id: str) -> dict | None:
    conn = get_connection()
    conn.row_factory = lambda cursor, row: {
        col[0]: row[idx] for idx, col in enumerate(cursor.description)
    }
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT document_id, user_id, filename, text
        FROM documents
        WHERE document_id = ? AND user_id = ?
        """,
        (document_id, user_id)
    )

    row = cursor.fetchone()
    conn.close()
    return row


def list_documents(user_id: str) -> list[dict]:
    conn = get_connection()
    conn.row_factory = lambda cursor, row: {
        col[0]: row[idx] for idx, col in enumerate(cursor.description)
    }
    cursor = conn.cursor()

    cursor.execute(
        """
        SELECT document_id, filename
        FROM documents
        WHERE user_id = ?
        ORDER BY rowid DESC
        """,
        (user_id,)
    )

    rows = cursor.fetchall()
    conn.close()
    return rows
