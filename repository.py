from sqlalchemy.orm import Session
from models import Comment, CommentStatus
from datetime import datetime

class CommentRepository:
    def __init__(self, db: Session):
        self.db = db

    def create(self, author, content, post_id=None, email=None):
        comment = Comment(
            author=author,
            content=content,
            post_id=post_id,
            email=email
        )
        self.db.add(comment)
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def get_by_id(self, comment_id: int):
        return self.db.query(Comment).filter(Comment.id == comment_id).first()

    def get_all(self, post_id=None, status_filter=None, skip=0, limit=100):
        query = self.db.query(Comment)
        if post_id is not None:
            query = query.filter(Comment.post_id == post_id)
        if status_filter is not None:
            query = query.filter(Comment.status == status_filter)
        return query.offset(skip).limit(limit).all()

    def update(self, comment_id: int, content=None, status=None):
        comment = self.get_by_id(comment_id)
        if not comment:
            return None
        if content:
            comment.content = content
        if status:
            comment.status = status
        comment.updated_at = datetime.utcnow()
        self.db.commit()
        self.db.refresh(comment)
        return comment

    def delete(self, comment_id: int):
        comment = self.get_by_id(comment_id)
        if not comment:
            return None
        self.db.delete(comment)
        self.db.commit()
        return True

    def like(self, comment_id: int):
        comment = self.get_by_id(comment_id)
        if not comment:
            return None
        comment.likes += 1
        self.db.commit()
        self.db.refresh(comment)
        return comment
