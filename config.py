import os

BASE_DIR = os.path.abspath(os.path.dirname(__file__))


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "dev-secret-change-in-production")
    DATABASE_PATH = os.path.join(BASE_DIR, "blog.db")
    DATA_DIR = os.path.join(BASE_DIR, "data")
    DEBUG = False
    SITE_NAME = "Real Estate Magazine"
    SITE_URL = os.environ.get("SITE_URL", "http://localhost:8080")
    SITE_DESCRIPTION = "In-depth analysis of housing markets, mortgage rates, and real estate policy"


class DevelopmentConfig(Config):
    DEBUG = True


class ProductionConfig(Config):
    pass
