# Robotic Arm Package Sorting System

Flask web application for automated package classification based on dimensions and mass.

<img width="1515" height="866" alt="image" src="https://github.com/user-attachments/assets/afa89b83-f585-4094-ba4d-1bce44b0a070" />

## Classification Logic

Packages are sorted into three stacks:

- **STANDARD**: Neither bulky nor heavy
- **SPECIAL**: Either bulky OR heavy (not both)
- **REJECTED**: Both bulky AND heavy

### Criteria

- **Bulky**: Volume ≥ 1,000,000 cm³ OR any dimension ≥ 150 cm
- **Heavy**: Mass ≥ 20 kg

## Prerequisites

- Python 3.11+
- uv package manager (recommended) or pip

## Setup Instructions

### Option 1: Using uv (Recommended)

```bash
# Install uv package manager

# On macOS and Linux.
curl -LsSf https://astral.sh/uv/install.sh | sh

# On Windows.
powershell -ExecutionPolicy ByPass -c "irm https://astral.sh/uv/install.ps1 | iex"

# Create virtual environment and install dependencies
uv venv
source .venv/bin/activate  # On Windows: .venv\Scripts\activate
uv sync

# Start the application
flask run --host=0.0.0.0 --port=5000
```

### Option 2: Using pip

```bash
# Create virtual environment
python -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate

# Install dependencies
pip install flask flask-sqlalchemy gunicorn psycopg2-binary sqlalchemy werkzeug email-validator pytest

# Start the application
flask run --host=0.0.0.0 --port=5000
```

### Option 3: Replit

1. Open project in Replit workspace
2. Click "Run" button
3. Dependencies install automatically

## Running the Application

After setup, start the Flask application:

```bash
# Production server (recommended)
gunicorn --bind 0.0.0.0:5000 --reuse-port --reload main:app

# Development server (alternative)
python app.py
```

Access at `http://localhost:5000`

## Testing

Run the test suite:

```bash
# Run all tests
python -m pytest

# Verbose output
python -m pytest -v

# Specific test categories
python -m pytest test_app.py::TestPackageClassification -v
python -m pytest test_app.py::TestWebInterface -v
python -m pytest test_app.py::TestDatabaseOperations -v
```

### Test Coverage

- 19 automated tests
- Classification logic validation
- Web interface functionality
- Database operations
- Input validation
- Boundary condition testing

## Usage Examples

| Input | Classification | Reason |
|-------|---------------|---------|
| 10×10×10 cm, 5 kg | STANDARD | Neither bulky nor heavy |
| 200×10×10 cm, 5 kg | SPECIAL | Bulky (dimension ≥ 150 cm) |
| 10×10×10 cm, 25 kg | SPECIAL | Heavy (mass ≥ 20 kg) |
| 200×10×10 cm, 25 kg | REJECTED | Both bulky and heavy |

## Configuration

Optional environment variables:

```bash
SESSION_SECRET="your-secret-key"        # Flask session key
DATABASE_URL="sqlite:///robotic_arm.db" # Database connection
```

## Project Structure

```
├── app.py              # Flask application setup
├── main.py             # Application entry point  
├── models.py           # Database models
├── routes.py           # Routes and classification logic
├── test_app.py         # Test suite
├── templates/index.html # Web interface
├── static/             # CSS and JavaScript
└── pyproject.toml      # Dependencies
```

## API Endpoints

- `GET /` - Web interface
- `POST /process_package` - Submit package
- `POST /clear_history` - Clear history
- `GET /api/stats` - Statistics (JSON)

## Technical Stack

- **Backend**: Flask, SQLAlchemy
- **Frontend**: Bootstrap 5, Vanilla JavaScript  
- **Database**: SQLite (configurable)
- **Server**: Gunicorn WSGI
