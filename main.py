from fastapi import FastAPI, Depends, HTTPException, status
from sqlalchemy.orm import Session
from db import Base, engine, get_db
from repository import CommentRepository
from models import CommentStatus, Comment as CommentModel
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime

app = FastAPI(title="Comments API", version="1.0.0")

# Create tables
Base.metadata.create_all(bind=engine)

# Pydantic models
class CommentCreate(BaseModel):
    author: str
    content: str
    post_id: Optional[int] = None
    email: Optional[str] = None

class CommentUpdate(BaseModel):
    content: Optional[str] = None
    status: Optional[CommentStatus] = None

class CommentOut(BaseModel):
    id: int
    author: str
    content: str
    post_id: Optional[int]
    email: Optional[str]
    created_at: datetime
    updated_at: datetime
    status: CommentStatus
    likes: int

    class Config:
        orm_mode = True

# Endpoints
@app.get("/", tags=["Root"])
def root():
    return {"message": "Welcome to the Comments API", "version": "1.0.0"}

@app.post("/comments", response_model=CommentOut, status_code=status.HTTP_201_CREATED)
def create_comment(comment: CommentCreate, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    return repo.create(**comment.dict())

@app.get("/comments/{comment_id}", response_model=CommentOut)
def get_comment(comment_id: int, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    comment = repo.get_by_id(comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@app.get("/comments", response_model=List[CommentOut])
def get_comments(post_id: Optional[int] = None, status_filter: Optional[CommentStatus] = None,
                 skip: int = 0, limit: int = 100, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    return repo.get_all(post_id, status_filter, skip, limit)

@app.put("/comments/{comment_id}", response_model=CommentOut)
def update_comment(comment_id: int, update: CommentUpdate, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    comment = repo.update(comment_id, update.content, update.status)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@app.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT)
def delete_comment(comment_id: int, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    if not repo.delete(comment_id):
        raise HTTPException(status_code=404, detail="Comment not found")
    return None

@app.post("/comments/{comment_id}/like", response_model=CommentOut)
def like_comment(comment_id: int, db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    comment = repo.like(comment_id)
    if not comment:
        raise HTTPException(status_code=404, detail="Comment not found")
    return comment

@app.get("/stats")
def get_stats(db: Session = Depends(get_db)):
    repo = CommentRepository(db)
    all_comments = repo.get_all()
    total = len(all_comments)
    active = sum(1 for c in all_comments if c.status == CommentStatus.ACTIVE)
    total_likes = sum(c.likes for c in all_comments)
    return {"total_comments": total, "active_comments": active,
            "deleted_comments": total - active, "total_likes": total_likes}

@app.get("/health")
def health_check():
    return {"status": "healthy"}
