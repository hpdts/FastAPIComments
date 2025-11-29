from sqlalchemy import Column, Integer, String, DateTime, Enum
from datetime import datetime
from db import Base
import enum

class CommentStatus(str, enum.Enum):
    ACTIVE = "active"
    DELETED = "deleted"
    FLAGGED = "flagged"

class Comment(Base):
    __tablename__ = "comments"

    id = Column(Integer, primary_key=True, index=True)
    author = Column(String(100), nullable=False)
    content = Column(String(1000), nullable=False)
    post_id = Column(Integer, nullable=True)
    email = Column(String(100), nullable=True)
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow)
    status = Column(Enum(CommentStatus), default=CommentStatus.ACTIVE)
    likes = Column(Integer, default=0)
