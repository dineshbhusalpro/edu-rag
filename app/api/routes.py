from fastapi import APIRouter, Depends, HTTPException, UploadFile, File, Form, Query
from sqlalchemy.orm import Session
from sqlalchemy import func, distinct
from pydantic import BaseModel
from typing import Optional, List
from app.models.database import get_db, ContentFile, init_database
from app.services import ContentService, RAGService, SQLService

router = APIRouter()

# Pydantic models
class QuestionRequest(BaseModel):
    question: str
    persona: Optional[str] = "friendly"
    grade_filter: Optional[int] = None

class NLQueryRequest(BaseModel):
    question: str

# Dependency to get database session - removed, using get_db from models

# Service instances (lazy initialization)
content_service = None
rag_service = None
sql_service = None

def get_content_service():
    global content_service
    if content_service is None:
        content_service = ContentService()
    return content_service

def get_rag_service():
    global rag_service
    if rag_service is None:
        rag_service = RAGService()
    return rag_service

def get_sql_service():
    global sql_service
    if sql_service is None:
        sql_service = SQLService()
    return sql_service

@router.post("/upload-content")
async def upload_content(
    file: UploadFile = File(...),
    title: str = Form(...),
    topic: str = Form(...),
    grade: int = Form(...),
    db: Session = Depends(get_db)
):
    """Upload new textbook content with metadata"""
    try:
        # Validate file type
        if not file.filename.endswith('.txt'):
            raise HTTPException(status_code=400, detail="Only .txt files are supported")
        
        # Read file content
        content = await file.read()
        content_text = content.decode('utf-8')
        
        if not content_text.strip():
            raise HTTPException(status_code=400, detail="File content is empty")
        
        # Process content
        result = get_content_service().upload_content(db, title, topic, grade, content_text)
        
        return {
            "status": "success",
            "message": "Content uploaded successfully",
            "file_id": result["file_id"],
            "chunks_processed": result["chunks_processed"]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/ask")
async def ask_question(request: QuestionRequest):
    """Ask a question and get AI-generated answer using RAG"""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        # Validate persona
        valid_personas = ["friendly", "strict", "humorous"]
        if request.persona not in valid_personas:
            request.persona = "friendly"
        
        # Get RAG response
        result = get_rag_service().query_documents(
            question=request.question,
            persona=request.persona,
            grade_filter=request.grade_filter
        )
        
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/topics")
async def get_topics(
    grade: Optional[int] = Query(None, description="Filter by grade level"),
    db: Session = Depends(get_db)
):
    """Get list of available topics, optionally filtered by grade"""
    try:
        query = db.query(distinct(ContentFile.topic))
        
        if grade is not None:
            query = query.filter(ContentFile.grade == grade)
        
        topics = [topic[0] for topic in query.all()]
        
        return {
            "topics": topics,
            "total_count": len(topics),
            "grade_filter": grade
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/metrics")
async def get_metrics(db: Session = Depends(get_db)):
    """Get system metrics and statistics"""
    try:
        # Get basic counts
        total_files = db.query(func.count(ContentFile.id)).scalar()
        total_topics = db.query(func.count(distinct(ContentFile.topic))).scalar()
        total_grades = db.query(func.count(distinct(ContentFile.grade))).scalar()
        
        # Get grade distribution
        grade_distribution = db.query(
            ContentFile.grade,
            func.count(ContentFile.id)
        ).group_by(ContentFile.grade).all()
        
        # Get topic distribution
        topic_distribution = db.query(
            ContentFile.topic,
            func.count(ContentFile.id)
        ).group_by(ContentFile.topic).all()
        
        return {
            "total_files": total_files,
            "total_topics": total_topics,
            "total_grades": total_grades,
            "grade_distribution": [{"grade": grade, "count": count} for grade, count in grade_distribution],
            "topic_distribution": [{"topic": topic, "count": count} for topic, count in topic_distribution]
        }
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.post("/nl-query")
async def natural_language_query(
    request: NLQueryRequest,
    db: Session = Depends(get_db)
):
    """Execute natural language queries against the database"""
    try:
        if not request.question.strip():
            raise HTTPException(status_code=400, detail="Question cannot be empty")
        
        result = get_sql_service().natural_language_query(db, request.question)
        return result
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@router.get("/health")
async def health_check():
    """Health check endpoint"""
    return {"status": "healthy", "service": "EduRAG API"}