# Week 5 Day 5 – Second Half Task 2
## Chat Application – Tests, README and Demo

### Project Overview
A FastAPI-based mock chat application supporting API authentication, session management, rate limiting and streaming responses.

### Features
- API Key Authentication
- Create and Delete Chat Sessions
- Session Isolation
- Chat History
- Rate Limiting
- Mock Streaming Responses
- Health Check API
- Automated Tests

### Project Architecture

```text
week5_day5_secondhalf_task2/
│
├── main.py
├── requirements.txt
├── README.md
├── .env.example
└── tests/
    └── test_api.py
```

### Installation

1. Clone the repository.

```bash
git clone <your-repository-url>
```

2. Open the project folder.

```bash
cd week5_day5_secondhalf_task2
```

3. Create virtual environment.

```bash
python -m venv .venv
```

4. Activate environment (Windows).

```powershell
.venv\Scripts\activate
```

5. Install dependencies.

```bash
pip install -r requirements.txt
```

### Environment Setup

Create a `.env` file using `.env.example`.

```env
API_KEY=test-secret-key
```

Note: The current mock application uses a development API key configured in main.py. Environment variable integration is a future improvement.

### Run Application

```bash
uvicorn main:app --reload
```

Open API documentation:

http://127.0.0.1:8000/docs

### API Endpoints

| Method | Endpoint | Description |
|---|---|---|
| GET | / | Home |
| GET | /health | Health check |
| POST | /sessions | Create session |
| POST | /chat | Send message |
| POST | /chat/stream | Streaming reply |
| GET | /sessions/{session_id}/history | Chat history |
| DELETE | /sessions/{session_id} | Delete session |

### Run Tests

```bash
python -m pytest tests/test_api.py -v
```

### Test Coverage

```bash
python -m pytest --cov=main --cov-report=term-missing
```

Current results:
- Tests Passed: 9
- Code Coverage: 95%

### Demo Checklist

1. Create a new session.
2. Send a chat message.
3. Show streaming response.
4. Reload chat history.
5. Demonstrate rate limiting.
6. Show test coverage report.

### Interview Questions

**Q1. What if the LLM is down?**

We can handle failures using timeout, retry mechanisms, fallback responses and proper error handling.

**Q2. How do you control cost?**

We can control cost using token limits, model selection, caching, usage tracking and daily budget limits.

### Technologies Used

- Python
- FastAPI
- Pytest
- HTTPX
- Pytest-Cov
- Uvicorn

### Note

This project currently uses mock AI responses for testing and demonstration. It does not connect to a live LLM provider.