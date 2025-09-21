# EduRAG: Intelligent Tutor Using RAG and LangChain

An AI-powered educational tutoring system that leverages Retrieval-Augmented Generation (RAG), OpenAI APIs, and a SQL-based knowledge base to deliver smart, context-aware educational responses to student queries.

## Features

- **Content Upload & Management**: Upload .txt files with educational content and metadata
- **Vector Embedding & Semantic Retrieval**: Convert content into embeddings using OpenAI and store in Chroma vector database
- **RAG-Based Question Answering**: Intelligent responses using retrieved context and OpenAI GPT models
- **Tutor Personas**: Configurable response styles (friendly, strict, humorous)
- **Natural Language SQL Querying**: Ask questions about the database in natural language
- **RESTful API**: Complete API interface for all functionalities

## Technology Stack

- **Backend**: FastAPI
- **Database**: PostgreSQL
- **Vector Store**: Chroma
- **LLM**: OpenAI GPT models
- **Deployment**: Docker + Nginx + Gunicorn

## Project Structure

```
edurag/
├── app/
│   ├── __init__.py
│   ├── main.py
│   ├── config.py
│   ├── models/
│   │   ├── __init__.py
│   │   └── database.py
│   ├── services/
│   │   ├── __init__.py
│   │   ├── content_service.py
│   │   ├── rag_service.py
│   │   └── sql_service.py
│   └── api/
│       ├── __init__.py
│       └── routes.py
├── docker-compose.yml
├── Dockerfile
├── nginx.conf
├── requirements.txt
├── .env.example
└── README.md
```

## Setup Instructions

### Prerequisites

- Docker and Docker Compose
- OpenAI API key

### Environment Setup

1. **Clone the repository**
   ```bash
   git clone <repository-url>
   cd edu-rag
   ```

2. **Create environment file**
   ```bash
   cp .env.example .env
   ```

3. **Configure environment variables**
   ```bash
   # Edit .env file
   DATABASE_URL=postgresql://postgres:password@postgres:5432/edurag
   OPENAI_API_KEY=your_openai_api_key_here
   CHROMA_PERSIST_DIRECTORY=/app/chroma_db
   ```

### Deployment with Docker

1. **Build and start services**
   ```bash
   docker-compose up --build
   ```

2. **Verify deployment**
   - API will be available at: `http://localhost`
   - API documentation: `http://localhost/docs`
   - Health check: `http://localhost/health`

### Local Development Setup

1. **Install dependencies**
   ```bash
   pip install -r requirements.txt
   ```

2. **Set up PostgreSQL**
   ```bash
   # Install PostgreSQL and create database
   createdb edurag
   ```

3. **Run the application**
   ```bash
   uvicorn app.main:app --reload --host 0.0.0.0 --port 8000
   ```

## API Endpoints

### Content Management

#### Upload Content
```http
POST /api/v1/upload-content
Content-Type: multipart/form-data

Parameters:
- file: .txt file (required)
- title: string (required)
- topic: string (required)  
- grade: integer (required)

Response:
{
    "status": "success",
    "file_id": 123,
    "chunks_processed": 45
}
```

### Question Answering

#### Ask Question
```http
POST /api/v1/ask
Content-Type: application/json

Body:
{
    "question": "Explain quadratic equations",
    "persona": "friendly",
    "grade_filter": 8
}

Response:
{
    "answer": "Quadratic equations are...",
    "sources": [
        {
            "title": "Algebra Basics",
            "topic": "Mathematics",
            "grade": 8
        }
    ],
    "confidence": 0.85
}
```

### Data Retrieval

#### Get Topics
```http
GET /api/v1/topics?grade=8

Response:
{
    "topics": ["Algebra", "Geometry", "Statistics"],
    "total_count": 3,
    "grade_filter": 8
}
```

#### Get Metrics
```http
GET /api/v1/metrics

Response:
{
    "total_files": 156,
    "total_topics": 45,
    "total_grades": 12,
    "grade_distribution": [
        {"grade": 8, "count": 25}
    ],
    "topic_distribution": [
        {"topic": "Mathematics", "count": 30}
    ]
}
```

### Natural Language SQL

#### Execute Natural Language Query
```http
POST /api/v1/nl-query
Content-Type: application/json

Body:
{
    "question": "What topics are covered in Grade 5?"
}

Response:
{
    "question": "What topics are covered in Grade 5?",
    "sql_query": "SELECT DISTINCT topic FROM content_files WHERE grade = 5;",
    "result": "Mathematics\nScience\nEnglish"
}
```

## Tutor Personas

The system supports three configurable personas:

- **friendly**: Encouraging and supportive responses
- **strict**: Formal and precise explanations
- **humorous**: Light-hearted with analogies and examples

## Nginx Configuration

The system uses Nginx as a reverse proxy:

- **Port 80**: Nginx (external access)
- **Port 8000**: FastAPI backend (internal)
- **Port 5432**: PostgreSQL (internal)

## Docker Services

- **nginx**: Reverse proxy server
- **backend**: FastAPI application
- **postgres**: PostgreSQL database

## Usage Examples

### 1. Upload Educational Content
```bash
curl -X POST "http://localhost/api/v1/upload-content" \
  -H "Content-Type: multipart/form-data" \
  -F "file=@math_chapter1.txt" \
  -F "title=Algebra Fundamentals" \
  -F "topic=Mathematics" \
  -F "grade=8"
```

### 2. Ask a Question
```bash
curl -X POST "http://localhost/api/v1/ask" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How do you solve quadratic equations?",
    "persona": "friendly",
    "grade_filter": 8
  }'
```

### 3. Query Database
```bash
curl -X POST "http://localhost/api/v1/nl-query" \
  -H "Content-Type: application/json" \
  -d '{
    "question": "How many files are uploaded for Grade 10?"
  }'
```

## Development

### Adding New Features

1. **Services**: Add new service classes in `app/services/`
2. **Models**: Define database models in `app/models/`
3. **Routes**: Add API endpoints in `app/api/routes.py`

### Testing

```bash
# Run with test database
DATABASE_URL=postgresql://postgres:password@localhost:5432/edurag_test python -m pytest
```

## Troubleshooting

### Common Issues

1. **OpenAI API Key**: Ensure your API key is valid and has sufficient credits
2. **Database Connection**: Check PostgreSQL is running and accessible
3. **Chroma Directory**: Ensure write permissions for the Chroma data directory
4. **File Upload**: Only .txt files are supported

### Logs

```bash
# View application logs
docker-compose logs backend

# View Nginx logs  
docker-compose logs nginx

# View database logs
docker-compose logs postgres
```