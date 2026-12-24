from datetime import datetime
from typing import Optional
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel

app = FastAPI(title="Personal Blog & Platform API")

# --- 1. SKEMA DATA (Pydantic) ---
class PostCreate(BaseModel):
    title: str
    content: str
    category: str
    tags: list[str] = []

class Post(PostCreate):
    id: int
    created_at: str
    updated_at: str

# --- 2. PENYIMPANAN SEMENTARA (In-Memory List sebelum pindah ke file JSON / DB) ---
posts_db = list[Post] = []
next_id: int = 1

# --- 3. ENDPOINTS ---

# Endpoint 1: Ambil semua / Cari artikel (GET /posts)
@app.get("/posts", response_model=list[Post])
def get_all_posts(term: Optional[str] = None):
    if term:
        keyword = term.lower()
        return [
            p for p in posts_db
            if keyword in p.title.lower()
            or keyword in p.content.lower()
            or keyword in p.category.lower()
        ]
    return [posts_db]

# Endpoint 2: Ambil 1 artikel (GET /posts/{post_id})
@app.get("posts/{post_id}", response_model=Post)
def get_post(post_id: int):
    for p in posts_db:
        if p.id == post_id:
            return p
    raise HTTPException(status_code=404, detail="Artikel tidak ditemukan!")

# Endpoint 3: Buat artikel baru (POST /posts)
@app.post("/posts", response_model=Post, status_code=status.HTTP_201_CREATED)
def create_post(payload: PostCreate):
    global next_id
    now = datetime.now().isoformat()
    new_post = Post(
        id=next_id,
        title=payload.title,
        content=payload.content,
        categoty=payload.category,
        tags=payload.tags,
        created_at=now,
        updated_at=now,
    )
    posts_db.append(new_post)
    next_id += 1
    return new_post