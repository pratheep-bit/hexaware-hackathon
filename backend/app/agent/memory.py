import json
import logging
from sqlalchemy.orm import Session
from app.models import ChatMessage

logger = logging.getLogger(__name__)

def save_chat_message(db: Session, session_id: str, role: str, content: str, action_data: dict = None):
    msg = ChatMessage(
        session_id=session_id,
        role=role,
        content=content,
        action_data=json.dumps(action_data) if action_data else None
    )
    db.add(msg)
    db.commit()
    db.refresh(msg)
    return msg

def get_session_messages(db: Session, session_id: str):
    msgs = db.query(ChatMessage).filter(ChatMessage.session_id == session_id).order_by(ChatMessage.created_at.asc()).all()
    result = []
    for m in msgs:
        data = None
        if m.action_data:
            try:
                data = json.loads(m.action_data)
            except (json.JSONDecodeError, TypeError) as e:
                logger.warning(f"Failed to deserialize action_data for chat message {m.id}: {e}")
                data = None
        result.append({
            "id": m.id,
            "session_id": m.session_id,
            "role": m.role,
            "content": m.content,
            "action_data": data,
            "created_at": m.created_at.isoformat() if m.created_at else None
        })
    return result
