Phase 2: REST API Development
API Technologies

FastAPI, Uvicorn, Python Requests, Pytest, HTTPX and Python-dotenv.

Install Dependencies
python -m pip install -r requirements.txt

Generate Source Data
python scripts/generate_data.py

Configure Authentication

Create a private .env file containing RETAIL360_API_KEY. Never commit the .env file.

Start API Server
python -m uvicorn api.main:app --host 127.0.0.1 --port 8000 --reload

API Documentation

http://127.0.0.1:8000/docs

Health Check

http://127.0.0.1:8000/health

API Features
Nine source dataset endpoints
API key authentication
Offset-based pagination
Exact-match filtering
POST order search
HTTP error handling
JSON response generation
Automated API testing
Execute Tests
python -m pytest tests/test_api.py -v


Expected: 19 tests passed.

Test API Connectivity
python scripts/test_api_connection.py


Expected available records: 15066.

Text automatically formatted with Format Magic