# FastAPI Comments API

A simple FastAPI application that allows users to post, view, update, and manage comments.

## Features

- **Create Comments**: Post new comments with author name and content
- **Read Comments**: View all comments or filter by post ID and status
- **Update Comments**: Edit comment content or change status
- **Delete Comments**: Remove comments from the system
- **Like Comments**: Add likes to comments
- **Statistics**: View comment statistics
- **Health Check**: Monitor API health

## Installation

1. Clone or download this repository
2. Install dependencies:

```bash
pip install -r requirements.txt
```

## Running the API

Start the server:

```bash
uvicorn main:app --reload
```

The API will be available at `http://localhost:8000`

### Interactive Documentation

- **Swagger UI**: http://localhost:8000/docs
- **ReDoc**: http://localhost:8000/redoc

## API Endpoints

### Root
- `GET /` - Welcome message and available endpoints

### Comments
- `POST /comments` - Create a new comment
- `GET /comments` - Get all comments (with optional filtering)
- `GET /comments/{comment_id}` - Get a specific comment
- `PUT /comments/{comment_id}` - Update a comment
- `DELETE /comments/{comment_id}` - Delete a comment
- `POST /comments/{comment_id}/like` - Like a comment

### Statistics
- `GET /stats` - Get comment statistics

### Health
- `GET /health` - Health check

## Usage Examples

### Create a Comment
```bash
curl -X POST "http://localhost:8000/comments" \
  -H "Content-Type: application/json" \
  -d '{
    "author": "John Doe",
    "content": "This is a great post!",
    "post_id": 1,
    "email": "john@example.com"
  }'
```

### Get All Comments
```bash
curl "http://localhost:8000/comments"
```

### Get Comments for a Specific Post
```bash
curl "http://localhost:8000/comments?post_id=1"
```

### Update a Comment
```bash
curl -X PUT "http://localhost:8000/comments/1" \
  -H "Content-Type: application/json" \
  -d '{
    "content": "Updated comment content"
  }'
```

### Delete a Comment
```bash
curl -X DELETE "http://localhost:8000/comments/1"
```

### Like a Comment
```bash
curl -X POST "http://localhost:8000/comments/1/like"
```

### Get Statistics
```bash
curl "http://localhost:8000/stats"
```

## Data Models

### CommentCreate (Request)
```json
{
  "author": "string (1-100 chars)",
  "content": "string (1-1000 chars)",
  "post_id": "integer (optional)",
  "email": "string (optional)"
}
```

### Comment (Response)
```json
{
  "id": "integer",
  "author": "string",
  "content": "string",
  "post_id": "integer or null",
  "email": "string or null",
  "created_at": "datetime",
  "updated_at": "datetime",
  "status": "active | deleted | flagged",
  "likes": "integer"
}
```

## Comment Status

- **ACTIVE**: Normal comment
- **DELETED**: Marked for deletion
- **FLAGGED**: Flagged for review

## Notes

- Comments are stored in-memory (not persistent)
- For production use, integrate a proper database
- The API supports CORS and can be extended with authentication
- Pagination is supported via `limit` and `skip` query parameters
