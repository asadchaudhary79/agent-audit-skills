import os

JWT_SECRET = os.getenv("JWT_SECRET", "dev-only-jwt-secret")
DATABASE_URL = os.getenv("DATABASE_URL", "postgresql://app:fixture-pg-pass@db:5432/items")
STRIPE_KEY = os.environ["STRIPE_SECRET_KEY"]
UPLOAD_DIR = "/srv/uploads"
PARTNER_API = "https://partner.example.invalid/notify"
