import os
from pathlib import Path

BASE_DIR = Path(__file__).resolve().parent

SECRET_KEY = os.environ.get("SECRET_KEY", "obuv-demo-exam-secret-key")

DATABASE_URL = os.environ.get(
    "DATABASE_URL",
    f"sqlite:///{BASE_DIR / 'obuv.db'}",
)
# DATABASE_URL = "mysql+mysqldb://root:password@localhost:3306/shoes?charset=utf8mb4"

UPLOAD_FOLDER = BASE_DIR / "static" / "images" / "products"
ALLOWED_EXTENSIONS = {"png", "jpg", "jpeg", "gif", "webp"}
