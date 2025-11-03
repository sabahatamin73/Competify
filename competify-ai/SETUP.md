# Competify.AI Setup Guide

Complete setup guide for getting Competify.AI running on your local machine.

## Table of Contents
- [Prerequisites](#prerequisites)
- [Project Overview](#project-overview)
- [Backend Setup](#backend-setup)
- [Frontend Setup](#frontend-setup)
- [Database Setup](#database-setup)
- [Running the Application](#running-the-application)
- [Troubleshooting](#troubleshooting)

---

## Prerequisites

Before you begin, ensure you have the following installed on your system:

### Required Software
- **Python 3.9+** - [Download here](https://www.python.org/downloads/)
- **Node.js 16+** and **npm** - [Download here](https://nodejs.org/)
- **PostgreSQL 12+** - [Download here](https://www.postgresql.org/download/)
- **Git** - [Download here](https://git-scm.com/downloads)

### API Keys Required
You'll need to obtain the following API keys:
- **OpenAI API Key** (required) - Get from [OpenAI Platform](https://platform.openai.com/api-keys)
- **OpenRouter API Key** (optional) - Get from [OpenRouter](https://openrouter.ai/)
- **ScraperAPI Key** (optional) - Get from [ScraperAPI](https://www.scraperapi.com/)
- **Etsy API Key** (optional) - Get from [Etsy Developers](https://www.etsy.com/developers/)

---

## Project Overview

Competify.AI is a competitive intelligence platform consisting of:
- **Backend** - FastAPI application with web scrapers and pricing intelligence
- **Frontend** - React dashboard for data visualization
- **Database** - PostgreSQL for storing product data

**Project Structure:**
```
competify-ai/
├── backend/           # FastAPI backend
│   ├── main.py       # Main application entry point
│   ├── orchestrator.py # LLM-powered query router
│   ├── config.py     # Configuration settings
│   ├── .env          # Environment variables
│   ├── database/     # Database models and config
│   ├── models/       # SQLAlchemy models
│   ├── scrappers/    # Web scraping modules
│   └── tools/        # Analysis tools (pricing, etc.)
└── frontend/
    └── competify-dashboard/  # React dashboard
        ├── src/
        ├── public/
        └── package.json
```

---

## Backend Setup

### 1. Navigate to Backend Directory
```bash
cd backend
```

### 2. Create Python Virtual Environment
**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
```

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Install Python Dependencies
```bash
pip install --upgrade pip
pip install -r requirements.txt
```

**Core dependencies include:**
- `fastapi` - Web framework
- `uvicorn` - ASGI server
- `sqlalchemy` - ORM for database
- `psycopg2-binary` - PostgreSQL adapter
- `python-dotenv` - Environment variable management
- `openai` - OpenAI API client
- `beautifulsoup4` - Web scraping
- `selenium` - Browser automation
- `requests` - HTTP library

### 4. Configure Environment Variables

Create or update the `.env` file in the backend directory:

```env
# Required
OPENAI_API_KEY=your_openai_api_key_here
DATABASE_URL=postgresql+psycopg2://postgres:YOUR_PASSWORD@localhost:5432/competify_ai

# Optional
OPENROUTER_API_KEY=your_openrouter_api_key_here
SCRAPERAPI_KEY=your_scraperapi_key_here
ETSY_API_KEY=your_etsy_api_key_here
```

**Important:** Replace the placeholder values with your actual credentials:
- `your_openai_api_key_here` - Your OpenAI API key
- `YOUR_PASSWORD` - Your PostgreSQL password (default is often `postgres`)
- Other optional keys if you have them

---

## Database Setup

### 1. Install PostgreSQL
Download and install PostgreSQL from [postgresql.org](https://www.postgresql.org/download/)

### 2. Create Database

**Option A: Using psql command line**
```bash
# Open PostgreSQL shell
psql -U postgres

# Create database
CREATE DATABASE competify_ai;

# Exit psql
\q
```

**Option B: Using pgAdmin**
1. Open pgAdmin
2. Right-click "Databases" → "Create" → "Database"
3. Name: `competify_ai`
4. Click "Save"

### 3. Verify Database Connection

The backend will automatically create tables on first run. To verify your connection:

```bash
# From backend directory with venv activated
python check_db.py
```

---

## Frontend Setup

### 1. Navigate to Frontend Directory
```bash
cd frontend/competify-dashboard
```

### 2. Install Node Dependencies
```bash
npm install
```

This will install:
- React 19.2.0
- Axios (API client)
- Recharts (charting library)
- Tailwind CSS (styling)
- And other dependencies

### 3. Configure API Endpoint (if needed)

The frontend connects to `http://localhost:8000` by default. If you need to change this, update the API base URL in your frontend source files.

---

## Running the Application

### Start the Backend

1. Open a terminal and navigate to the backend directory:
```bash
cd backend
```

2. Activate your virtual environment:
**Windows:**
```bash
venv\Scripts\activate
```
**macOS/Linux:**
```bash
source venv/bin/activate
```

3. Start the FastAPI server:
```bash
uvicorn main:app --reload
```

The backend will be available at: **http://localhost:8000**

**API Documentation available at:**
- Swagger UI: http://localhost:8000/docs
- ReDoc: http://localhost:8000/redoc

### Start the Frontend

1. Open a **new terminal** and navigate to the frontend directory:
```bash
cd frontend/competify-dashboard
```

2. Start the React development server:
```bash
npm start
```

The frontend will automatically open at: **http://localhost:3000**

### Verify Everything is Working

1. **Backend Health Check:**
   - Visit http://localhost:8000/ping
   - Should return: `{"status": "ok"}`

2. **Frontend:**
   - Visit http://localhost:3000
   - You should see the Competify.AI dashboard

3. **Database:**
   - The backend will automatically create necessary tables on first run
   - Check backend console for any database errors

---

## API Endpoints

Once running, you can test these key endpoints:

- `GET /` - Welcome message
- `GET /ping` - Health check
- `POST /analyze` - Scrape and analyze products
- `GET /products/search` - Search products in database
- `GET /pricing/intelligence` - Get pricing analytics
- `POST /orchestrate` - Natural language query processing

**Example API call:**
```bash
curl -X POST http://localhost:8000/analyze \
  -H "Content-Type: application/json" \
  -d '{"prompt": "wireless earbuds", "fetch_details": true}'
```

---

## Troubleshooting

### Database Connection Issues

**Error: `could not connect to server`**
- Ensure PostgreSQL is running
- Check your DATABASE_URL in `.env` has correct credentials
- Verify the database `competify_ai` exists

**Solution:**
```bash
# Check if PostgreSQL is running (Windows)
sc query postgresql-x64-15

# Start PostgreSQL service (Windows)
net start postgresql-x64-15

# macOS/Linux
sudo service postgresql status
sudo service postgresql start
```

### Backend Issues

**Error: `ModuleNotFoundError`**
- Ensure virtual environment is activated
- Reinstall dependencies: `pip install -r requirements.txt`

**Error: `OPENAI_API_KEY not found`**
- Check your `.env` file exists in the backend directory
- Verify the API key is correctly set (no extra spaces)

**Error: Port 8000 already in use**
```bash
# Use a different port
uvicorn main:app --reload --port 8001
```

### Frontend Issues

**Error: `npm command not found`**
- Install Node.js from [nodejs.org](https://nodejs.org/)

**Error: `Port 3000 already in use`**
- The terminal will prompt you to use a different port (type 'y')
- Or kill the process using port 3000

**Error: Cannot connect to backend**
- Ensure backend is running on http://localhost:8000
- Check for CORS errors in browser console
- Verify the backend CORS settings allow localhost:3000

### Web Scraping Issues

**Scrapers not returning data:**
- Some websites block automated requests
- Consider using the SCRAPERAPI_KEY for better reliability
- Check internet connection
- Some scrapers may need updates if website structure changes

---

## Development Tips

### Hot Reload
Both frontend and backend support hot reload:
- **Backend**: `--reload` flag automatically restarts on code changes
- **Frontend**: React dev server automatically reloads

### Viewing Database
Use the included utility script:
```bash
cd backend
python view_database.py
```

### Testing the Orchestrator
Test natural language queries:
```bash
cd backend
python orchestrator.py
```

### Checking Products
```bash
cd backend
python check_products.py
```

---

## Next Steps

Once setup is complete:

1. **Explore the API docs** at http://localhost:8000/docs
2. **Test product scraping** using the `/analyze` endpoint
3. **Try the orchestrator** with natural language queries
4. **View pricing intelligence** analytics
5. **Customize scrapers** in the `scrappers/` directory

---

## Additional Resources

- **FastAPI Documentation**: https://fastapi.tiangolo.com/
- **React Documentation**: https://react.dev/
- **SQLAlchemy Documentation**: https://docs.sqlalchemy.org/
- **PostgreSQL Documentation**: https://www.postgresql.org/docs/

---

## Support

For issues or questions:
1. Check the troubleshooting section above
2. Review error messages in terminal output
3. Check API documentation at http://localhost:8000/docs
4. Review existing issues in the project repository

---

## Project Status

This is a development setup. For production deployment:
- Set up proper environment variable management
- Configure production database
- Set up reverse proxy (nginx)
- Enable HTTPS
- Configure proper CORS settings
- Set up monitoring and logging
