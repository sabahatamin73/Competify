# Competify.AI

> Intelligent competitive intelligence platform for e-commerce product analysis, pricing intelligence, and market insights.

## Overview

Competify.AI helps you analyze competitive products across multiple e-commerce platforms (Amazon, Daraz, eBay, Etsy) and provides AI-powered pricing intelligence and market insights.

### Key Features

- **Multi-Source Product Scraping** - Scrape products from Amazon, Daraz, eBay, and Etsy
- **AI-Powered Query Orchestration** - Use natural language to query product data
- **Pricing Intelligence** - Advanced pricing analytics and recommendations
- **Market Insights** - Price distribution, competitive positioning, and value analysis
- **Interactive Dashboard** - React-based visualization of product data and analytics
- **REST API** - Full-featured FastAPI backend for programmatic access

### Tech Stack

**Backend:**
- FastAPI (Python web framework)
- SQLAlchemy + PostgreSQL (Database)
- OpenAI API (LLM orchestration)
- BeautifulSoup + Selenium (Web scraping)

**Frontend:**
- React 19
- Tailwind CSS
- Recharts (Data visualization)
- Axios (HTTP client)

## Getting Started

### Installation Guides

Choose the guide that fits your experience level:

1. **[SETUP.md](SETUP.md)** - Complete step-by-step setup guide with troubleshooting
2. **[QUICKSTART.md](QUICKSTART.md)** - Fast setup for experienced developers

### Prerequisites

- Python 3.9+
- Node.js 16+
- PostgreSQL 12+
- OpenAI API Key ([Get one here](https://platform.openai.com/api-keys))

### Quick Install

```bash
# 1. Create database
psql -U postgres -c "CREATE DATABASE competify_ai;"

# 2. Setup backend
cd backend
python -m venv venv
source venv/bin/activate  # or venv\Scripts\activate on Windows
pip install -r requirements.txt
# Configure .env file with your API keys
uvicorn main:app --reload

# 3. Setup frontend (in new terminal)
cd frontend/competify-dashboard
npm install
npm start
```

Visit:
- Frontend: http://localhost:3000
- Backend API: http://localhost:8000
- API Docs: http://localhost:8000/docs

## Usage Examples

### 1. Natural Language Queries
```bash
POST http://localhost:8000/orchestrate
{
  "query": "What's the best value for wireless earbuds under $50?"
}
```

### 2. Product Analysis
```bash
POST http://localhost:8000/analyze
{
  "prompt": "men's running shoes",
  "fetch_details": true
}
```

### 3. Pricing Intelligence
```bash
GET http://localhost:8000/pricing/intelligence
```

## API Endpoints

| Endpoint | Method | Description |
|----------|--------|-------------|
| `/analyze` | POST | Scrape and analyze products |
| `/orchestrate` | POST | Natural language query processing |
| `/products/search` | GET | Search products in database |
| `/pricing/intelligence` | GET | Comprehensive pricing analytics |
| `/pricing/recommendation` | GET | Get pricing recommendations |
| `/pricing/charts` | GET | Chart-ready pricing data |

Full API documentation: http://localhost:8000/docs

## Project Structure

```
competify-ai/
├── backend/
│   ├── main.py              # FastAPI application
│   ├── orchestrator.py      # LLM query router
│   ├── config.py            # Configuration
│   ├── pricing_intelligence.py  # Pricing analysis
│   ├── database/            # Database config & models
│   ├── models/              # SQLAlchemy models
│   ├── scrappers/           # Web scrapers
│   └── tools/               # Analysis tools
├── frontend/
│   └── competify-dashboard/
│       ├── src/             # React components
│       └── public/          # Static assets
├── SETUP.md                 # Detailed setup guide
├── QUICKSTART.md            # Quick setup guide
└── README.md                # This file
```

## Features in Detail

### Product Scraping
- Concurrent scraping across multiple platforms
- Smart rate limiting and retry logic
- Optional detailed product information (features, specs, etc.)
- Automatic categorization

### Pricing Intelligence
Analyzes products to provide:
- Price statistics (min, max, avg, median, std dev)
- Price distribution across buckets
- Price vs. rating correlation
- Competitive positioning heatmaps
- Value-based product ranking
- Smart pricing recommendations with confidence scores

### LLM Orchestrator
Powered by OpenAI/OpenRouter, intelligently routes queries to appropriate analysis tools:
- Understands natural language queries
- Extracts parameters and filters
- Suggests appropriate visualizations
- Returns structured data for frontend

## Configuration

### Environment Variables

Create `backend/.env`:

```env
# Required
OPENAI_API_KEY=sk-...
DATABASE_URL=postgresql+psycopg2://postgres:password@localhost:5432/competify_ai

# Optional
OPENROUTER_API_KEY=sk-or-v1-...
SCRAPERAPI_KEY=...
ETSY_API_KEY=...
```

## Development

### Backend Development
```bash
cd backend
source venv/bin/activate
uvicorn main:app --reload  # Auto-reload on changes
```

### Frontend Development
```bash
cd frontend/competify-dashboard
npm start  # Auto-reload on changes
```

### Database Tools
```bash
cd backend
python view_database.py     # View database contents
python check_db.py          # Check database connection
python check_products.py    # Check product data
```

## Troubleshooting

### Database Connection Failed
Ensure PostgreSQL is running:
```bash
# Windows
sc query postgresql-x64-15
net start postgresql-x64-15

# Linux/Mac
sudo service postgresql status
sudo service postgresql start
```

### API Key Errors
- Verify `.env` file is in `backend/` directory
- Check API key format (no extra spaces)
- Ensure OpenAI account has credits

### Scraping Issues
- Some sites may block automated requests
- Use SCRAPERAPI_KEY for better reliability
- Check internet connection
- Review scraper logs for specific errors

For more troubleshooting, see [SETUP.md](SETUP.md#troubleshooting)

## Roadmap

- [ ] Additional e-commerce platform support
- [ ] Historical price tracking
- [ ] Email alerts for price changes
- [ ] Competitor monitoring
- [ ] Export to CSV/Excel
- [ ] Advanced filtering and search
- [ ] User authentication
- [ ] Dashboard customization

## Contributing

1. Fork the repository
2. Create a feature branch
3. Commit your changes
4. Push to the branch
5. Create a Pull Request

## License

This project is private and proprietary.

## Support

For setup help:
1. Check [SETUP.md](SETUP.md) for detailed instructions
2. Review [Troubleshooting](#troubleshooting) section
3. Check API docs at http://localhost:8000/docs

---

**Built with ❤️ for competitive intelligence**
