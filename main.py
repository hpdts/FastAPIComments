from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field
from typing import List, Optional
from datetime import datetime
from enum import Enum

app = FastAPI(title="Comments API", version="1.0.0")

# ---------------------------------------------------------
# Attach in-memory DB to app.state
# ---------------------------------------------------------
app.state.comments_db: List = []
app.state.comment_counter: int = 0

# Enums
class CommentStatus(str, Enum):
    ACTIVE = "active"
    DELETED = "deleted"
    FLAGGED = "flagged"

# Pydantic Models
class CommentCreate(BaseModel):
    author: str = Field(..., min_length=1, max_length=100)
    content: str = Field(..., min_length=1, max_length=1000)
    post_id: Optional[int] = Field(default=None)
    email: Optional[str] = Field(default=None)

class Comment(CommentCreate):
    id: int
    created_at: datetime
    updated_at: datetime
    status: CommentStatus = CommentStatus.ACTIVE
    likes: int = 0

class CommentUpdate(BaseModel):
    content: Optional[str] = Field(None, min_length=1, max_length=1000)
    status: Optional[CommentStatus] = None

# ---------------------------------------------------------
# Endpoints
# ---------------------------------------------------------
@app.get("/", tags=["Root"])
def root():
    return {
        "message": "Welcome to the Comments API",
        "version": "1.0.0",
        "endpoints": {
            "create_comment": "POST /comments",
            "get_comments": "GET /comments",
            "get_comment": "GET /comments/{comment_id}",
            "update_comment": "PUT /comments/{comment_id}",
            "delete_comment": "DELETE /comments/{comment_id}",
            "like_comment": "POST /comments/{comment_id}/like"
        }
    }

@app.post("/comments", response_model=Comment, status_code=status.HTTP_201_CREATED, tags=["Comments"])
def create_comment(comment: CommentCreate):
    app.state.comment_counter += 1
    new_comment = Comment(
        id=app.state.comment_counter,
        author=comment.author,
        content=comment.content,
        post_id=comment.post_id,
        email=comment.email,
        created_at=datetime.now(),
        updated_at=datetime.now(),
        status=CommentStatus.ACTIVE,
        likes=0
    )
    app.state.comments_db.append(new_comment)
    return new_comment

@app.get("/comments", response_model=List[Comment], tags=["Comments"])
def get_comments(
    post_id: Optional[int] = None,
    status_filter: Optional[CommentStatus] = None,
    limit: int = 100,
    skip: int = 0
):
    filtered = app.state.comments_db
    if post_id is not None:
        filtered = [c for c in filtered if c.post_id == post_id]
    if status_filter is not None:
        filtered = [c for c in filtered if c.status == status_filter]
    return filtered[skip: skip + limit]

@app.get("/comments/{comment_id}", response_model=Comment, tags=["Comments"])
def get_comment(comment_id: int):
    comment = next((c for c in app.state.comments_db if c.id == comment_id), None)
    if not comment:
        raise HTTPException(status_code=404, detail=f"Comment {comment_id} not found")
    return comment

@app.put("/comments/{comment_id}", response_model=Comment, tags=["Comments"])
def update_comment(comment_id: int, comment_update: CommentUpdate):
    comment = next((c for c in app.state.comments_db if c.id == comment_id), None)
    if not comment:
        raise HTTPException(status_code=404, detail=f"Comment {comment_id} not found")
    if comment_update.content is not None:
        comment.content = comment_update.content
    if comment_update.status is not None:
        comment.status = comment_update.status
    comment.updated_at = datetime.now()
    return comment

@app.delete("/comments/{comment_id}", status_code=status.HTTP_204_NO_CONTENT, tags=["Comments"])
def delete_comment(comment_id: int):
    comment = next((c for c in app.state.comments_db if c.id == comment_id), None)
    if not comment:
        raise HTTPException(status_code=404, detail=f"Comment {comment_id} not found")
    app.state.comments_db = [c for c in app.state.comments_db if c.id != comment_id]
    return None

@app.post("/comments/{comment_id}/like", response_model=Comment, tags=["Comments"])
def like_comment(comment_id: int):
    comment = next((c for c in app.state.comments_db if c.id == comment_id), None)
    if not comment:
        raise HTTPException(status_code=404, detail=f"Comment {comment_id} not found")
    comment.likes += 1
    return comment

@app.get("/stats", tags=["Statistics"])
def get_stats():
    total = len(app.state.comments_db)
    active = sum(1 for c in app.state.comments_db if c.status == CommentStatus.ACTIVE)
    return {
        "total_comments": total,
        "active_comments": active,
        "deleted_comments": total - active,
        "total_likes": sum(c.likes for c in app.state.comments_db)
    }

@app.get("/health", tags=["Health"])
def health_check():
    return {"status": "healthy"}
