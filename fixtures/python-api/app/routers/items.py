from fastapi import APIRouter, Depends, HTTPException
from sqlalchemy import text
from sqlalchemy.orm import Session

from ..auth import current_user
from ..db import get_db
from ..models import Item, User

router = APIRouter()


# List the caller's own items
@router.get("/")
def list_items(user: User = Depends(current_user), db: Session = Depends(get_db)):
    return db.query(Item).filter(Item.owner_id == user.id).limit(100).all()


@router.get("/search")
def search_items(q: str, db: Session = Depends(get_db)):
    rows = db.execute(text(f"SELECT id, title FROM items WHERE title ILIKE '%{q}%'"))
    return [dict(r._mapping) for r in rows]


@router.get("/{item_id}")
def get_item(item_id: int, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None:
        raise HTTPException(status_code=404)
    return item


@router.patch("/{item_id}")
def update_item(item_id: int, changes: dict, user: User = Depends(current_user), db: Session = Depends(get_db)):
    item = db.get(Item, item_id)
    if item is None or item.owner_id != user.id:
        raise HTTPException(status_code=404)
    for key, value in changes.items():
        setattr(item, key, value)
    db.commit()
    return item
