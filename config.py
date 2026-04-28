import os


class Config:
    """
    Default config is SQLite for zero-setup local runs.
    For MySQL, set DATABASE_URL to something like:
      mysql+pymysql://user:password@localhost:3306/smart_budget?charset=utf8mb4
    """

    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-change-me")

    DATABASE_URL = os.environ.get("DATABASE_URL")
    SQLALCHEMY_DATABASE_URI = DATABASE_URL or os.environ.get("SQLALCHEMY_DATABASE_URI") or "sqlite:///smart_budget.db"
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    SESSION_COOKIE_HTTPONLY = True
    REMEMBER_COOKIE_HTTPONLY = True

