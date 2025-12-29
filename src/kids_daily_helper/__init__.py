"""Kids Daily Helper package initialization."""

__version__ = "0.1.0"
__author__ = "FatBobGo"
__description__ = (
    "A FastAPI web application to help kids track and log their daily activities"
)

from kids_daily_helper.main import app, main

__all__ = ["app", "main"]
