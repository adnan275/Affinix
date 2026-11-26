import json
import uuid
from typing import List, Dict, Any, Optional
from backend.core.database import db_session, get_db_connection

class MemoryManager:
    def __init__(self, candidate_id: Optional[str] = None):
        self.candidate_id = candidate_id

    def get_candidate_profile(self) -> Optional[Dict[str, Any]]:
        if not self.candidate_id:
            return None
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM candidates WHERE id = ?;", (self.candidate_id,))
        row = cursor.fetchone()
        if not row:
            conn.close()
            return None
        profile = dict(row)
        cursor.execute("SELECT skill_name, proficiency, years_experience FROM candidate_skills WHERE candidate_id = ?;", (self.candidate_id,))
        profile["skills"] = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return profile

    def save_memory(self, memory_type: str, key: str, value: str, confidence: float = 1.0):
        if not self.candidate_id:
            return
        mem_id = f"mem-{uuid.uuid4().hex[:8]}"
        with db_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT INTO candidate_memories (id, candidate_id, memory_type, memory_key, memory_value, confidence)
            VALUES (?, ?, ?, ?, ?, ?)
            """, (mem_id, self.candidate_id, memory_type, key, value, confidence))

    def get_memories(self) -> List[Dict[str, Any]]:
        if not self.candidate_id:
            return []
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT * FROM candidate_memories WHERE candidate_id = ? ORDER BY created_at DESC;", (self.candidate_id,))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows

    def get_conversation_history(self, session_id: str, limit: int = 10) -> List[Dict[str, Any]]:
        conn = get_db_connection()
        cursor = conn.cursor()
        cursor.execute("""
        SELECT role, content, tool_calls_json, tool_call_id, created_at
        FROM agent_messages
        WHERE session_id = ?
        ORDER BY id ASC
        LIMIT ?;
        """, (session_id, limit))
        rows = [dict(r) for r in cursor.fetchall()]
        conn.close()
        return rows

    def append_message(self, session_id: str, role: str, content: str, tool_calls: Optional[List[Dict[str, Any]]] = None, tool_call_id: Optional[str] = None):
        tool_json = json.dumps(tool_calls) if tool_calls else None
        with db_session() as conn:
            cursor = conn.cursor()
            cursor.execute("""
            INSERT OR IGNORE INTO agent_sessions (session_id, candidate_id, title)
            VALUES (?, ?, ?)
            """, (session_id, self.candidate_id, "Career Copilot Session"))
            
            cursor.execute("""
            INSERT INTO agent_messages (session_id, role, content, tool_calls_json, tool_call_id)
            VALUES (?, ?, ?, ?, ?)
            """, (session_id, role, content, tool_json, tool_call_id))
