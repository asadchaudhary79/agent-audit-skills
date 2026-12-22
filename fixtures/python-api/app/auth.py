import hashlib

import jwt
from fastapi import Depends, Header, HTTPException
from sqlalchemy.orm import Session

from .config import JWT_SECRET
from .db import get_db
from .models import User


def hash_password(password: str) -> str:
    return hashlib.md5(password.encode()).hexdigest()


def current_user(authorization: str = Header(...), db: Session = Depends(get_db)) -> User:
    token = authorization.removeprefix("Bearer ")
    claims = jwt.decode(token, JWT_SECRET, algorithms=["HS256"], options={"verify_signature": False})
    user = db.get(User, claims["sub"])
    if user is None:
        raise HTTPException(status_code=401)
    return user


def login(email: str, password: str, db: Session) -> str:
    user = db.query(User).filter(User.email == email).first()
    if user is None or user.password_hash != hash_password(password):
        raise HTTPException(status_code=401)
    return jwt.encode({"sub": user.id}, JWT_SECRET, algorithm="HS256")
