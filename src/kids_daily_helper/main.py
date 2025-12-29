"""Main FastAPI application for Kids Daily Helper."""

from contextlib import asynccontextmanager
from pathlib import Path

from fastapi import FastAPI
from fastapi.staticfiles import StaticFiles
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import FileResponse

from kids_daily_helper.config import settings
from kids_daily_helper.logger import logger
from kids_daily_helper.database import init_db, get_db_context
from kids_daily_helper.database.crud import create_activity, get_activity_by_name
from kids_daily_helper.api import router


@asynccontextmanager
async def lifespan(app: FastAPI):
    """Application lifespan manager."""
    # Startup
    logger.info("Starting Kids Daily Helper application...")
    init_db()

    # Initialize default activities if database is empty
    with get_db_context() as db:
        default_activities = [
            {
                "name": "Dancing",
                "icon": "🕺",
                "description": "Dance practice or dancing activities",
            },
            {
                "name": "Reading",
                "icon": "📚",
                "description": "Reading books or educational materials",
            },
            {
                "name": "Writing",
                "icon": "✍️",
                "description": "Writing practice or creative writing",
            },
            {
                "name": "Learning English",
                "icon": "🇬🇧",
                "description": "English language learning activities",
            },
            {
                "name": "Outdoor Activities",
                "icon": "🌳",
                "description": "Outdoor play and exercise",
            },
            {
                "name": "Arts & Crafts",
                "icon": "🎨",
                "description": "Creative arts and crafts projects",
            },
            {
                "name": "Music Practice",
                "icon": "🎵",
                "description": "Playing instruments or music lessons",
            },
            {
                "name": "Math Practice",
                "icon": "🧮",
                "description": "Mathematics exercises and problem solving",
            },
        ]

        for activity_data in default_activities:
            existing = get_activity_by_name(db, activity_data["name"])
            if not existing:
                create_activity(
                    db,
                    name=activity_data["name"],
                    icon=activity_data["icon"],
                    description=activity_data["description"],
                )
                logger.info(f"Created default activity: {activity_data['name']}")

    logger.info("Application startup complete")

    yield

    # Shutdown
    logger.info("Shutting down Kids Daily Helper application...")


# Create FastAPI app
app = FastAPI(
    title=settings.app_name,
    version=settings.app_version,
    description="A web application to help kids track and log their daily activities",
    lifespan=lifespan,
)

# Add CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.cors_origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Include API router
app.include_router(router)

# Mount static files
static_dir = Path(__file__).parent / "static"
app.mount("/static", StaticFiles(directory=str(static_dir)), name="static")


@app.get("/", include_in_schema=False)
async def root():
    """Serve the main HTML page."""
    return FileResponse(static_dir / "index.html")


def main():
    """Main entry point for running the application."""
    import uvicorn

    logger.info(f"Starting server on http://0.0.0.0:8000")
    uvicorn.run(
        "kids_daily_helper.main:app",
        host="0.0.0.0",
        port=8000,
        reload=settings.debug,
        log_level=settings.log_level.lower(),
    )


if __name__ == "__main__":
    main()
