# Kids Daily Helper 🌟

A modern, attractive FastAPI web application to help kids track and log their daily activities with SQLite storage, statistics visualization, and Docker deployment support.

![Python](https://img.shields.io/badge/python-3.12+-blue.svg)
![FastAPI](https://img.shields.io/badge/FastAPI-0.109+-green.svg)
![License](https://img.shields.io/badge/license-MIT-blue.svg)

## Features

✨ **Interactive Activity Tracking**
- Beautiful, kid-friendly UI with emoji icons
- One-click activity completion
- Visual feedback with animations
- Today's activity overview

📊 **Statistics & Analytics**
- Weekly and monthly activity charts
- Activity breakdown visualization
- Streak tracking with encouraging messages
- Beautiful Chart.js visualizations

🎯 **Default Activities**
- 🕺 Dancing
- 📚 Reading
- ✍️ Writing
- 🇬🇧 Learning English
- 🌳 Outdoor Activities
- 🎨 Arts & Crafts
- 🎵 Music Practice
- 🧮 Math Practice

🚀 **Production-Ready**
- Modular architecture
- Comprehensive logging
- SQLite database with proper indexing
- RESTful API with full documentation
- Docker deployment support
- Comprehensive test suite

## Tech Stack

- **Backend**: FastAPI, SQLAlchemy, Pydantic
- **Database**: SQLite
- **Frontend**: HTML5, CSS3, JavaScript, Chart.js
- **Testing**: pytest, pytest-cov
- **Deployment**: Docker, Docker Compose
- **Package Management**: uv

## Installation

### Prerequisites

- Python 3.12 or higher
- [uv](https://github.com/astral-sh/uv) package manager
- Docker and Docker Compose (for containerized deployment)

### Local Development Setup

1. **Clone the repository**
   ```bash
   cd /Users/bob/dev/python/fastapi-kids-daily-helper
   ```

2. **Install dependencies**
   ```bash
   uv sync
   ```

3. **Run the application**
   ```bash
   uv run uvicorn kids_daily_helper.main:app --reload
   ```

4. **Access the application**
   - Open your browser and navigate to: `http://localhost:8000`
   - API documentation: `http://localhost:8000/docs`

### Docker Deployment (Recommended for NAS)

1. **Build and run with Docker Compose**
   ```bash
   docker-compose up -d
   ```

2. **Access the application**
   - Application: `http://<your-nas-ip>:8000`
   - API docs: `http://<your-nas-ip>:8000/docs`

3. **View logs**
   ```bash
   docker-compose logs -f
   ```

4. **Stop the application**
   ```bash
   docker-compose down
   ```

### Data Persistence

When using Docker, data is persisted in:
- `./data/` - SQLite database
- `./logs/` - Application logs

These directories are automatically created and mounted as volumes.

## Usage

### For Kids

1. **Open the app** in your web browser
2. **Click on an activity** you've completed today
3. **Watch it light up** with a checkmark! ✅
4. **Check your streak** at the top to see how many days in a row you've been active
5. **View your progress** in the Weekly and Monthly tabs

### For Parents

- Monitor your kids' activities through the statistics dashboard
- View detailed breakdowns of which activities are most popular
- Track consistency with the streak feature
- Access the API at `/docs` for programmatic access

## API Endpoints

### Activities

- `GET /api/activities` - List all activities
- `POST /api/activities` - Create a new activity
- `GET /api/activities/{id}` - Get specific activity

### Activity Logs

- `POST /api/logs` - Log an activity completion
- `GET /api/logs/today` - Get today's completed activities
- `GET /api/logs/date/{date}` - Get activities for a specific date

### Statistics

- `GET /api/statistics/weekly` - Weekly statistics
- `GET /api/statistics/monthly` - Monthly statistics
- `GET /api/statistics/streak` - Current streak

### Health

- `GET /api/health` - Health check endpoint

For detailed API documentation, visit `/docs` when the application is running.

## Development

### Project Structure

```
fastapi-kids-daily-helper/
├── src/
│   └── kids_daily_helper/
│       ├── __init__.py
│       ├── main.py              # FastAPI application
│       ├── config.py            # Configuration
│       ├── logger.py            # Logging setup
│       ├── database/
│       │   ├── __init__.py
│       │   ├── connection.py   # Database connection
│       │   ├── models.py       # SQLAlchemy models
│       │   └── crud.py         # CRUD operations
│       ├── api/
│       │   ├── __init__.py
│       │   ├── routes.py       # API routes
│       │   └── schemas.py      # Pydantic schemas
│       └── static/
│           ├── index.html      # Frontend UI
│           ├── styles.css      # Styling
│           └── app.js          # Frontend logic
├── tests/
│   ├── __init__.py
│   ├── test_database.py
│   └── test_api.py
├── Dockerfile
├── docker-compose.yml
├── pyproject.toml
└── README.md
```

### Running Tests

```bash
# Run all tests
uv run pytest

# Run with coverage
uv run pytest --cov=src/kids_daily_helper --cov-report=term-missing

# Run specific test file
uv run pytest tests/test_database.py -v
```

### Code Quality

The project follows production-ready practices:
- Modular design with clear separation of concerns
- Comprehensive logging (no print statements)
- Type hints throughout
- Proper error handling
- Input validation with Pydantic
- Database indexing for performance

## Configuration

Configuration can be customized via environment variables:

```bash
# Database
DATABASE_URL=sqlite:///./data/kids_daily_helper.sqlite

# Logging
LOG_LEVEL=INFO
LOG_FILE=logs/app.log

# Application
DEBUG=false
```

For Docker deployment, set these in `docker-compose.yml`.

## Contributing

1. Follow the existing code structure
2. Add tests for new features
3. Ensure all tests pass
4. Update documentation as needed

## License

MIT License - feel free to use this project for your family!

## Support

For issues or questions, please open an issue on the repository.

---

Made with ❤️ for helping kids build great daily habits!
