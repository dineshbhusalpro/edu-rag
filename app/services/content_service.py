import chromadb
from openai import OpenAI
from sqlalchemy.orm import Session
from app.models.database import ContentFile
from app.config import settings
import uuid
import os

class ContentService:
    def __init__(self):
        # Validate OpenAI API key
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key is required")
            
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Ensure Chroma directory exists
        os.makedirs(settings.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
        
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        
        # Get or create collection
        try:
            self.collection = self.chroma_client.get_collection("edurag_content")
        except Exception:
            self.collection = self.chroma_client.create_collection("edurag_content")
    
    def upload_content(self, db: Session, title: str, topic: str, grade: int, content: str):
        """Upload and process content"""
        try:
            # Store in PostgreSQL
            db_content = ContentFile(
                title=title,
                topic=topic,
                grade=grade,
                content=content
            )
            db.add(db_content)
            db.commit()
            db.refresh(db_content)
            
            # Generate embeddings
            chunks = self._split_content(content)
            chunk_count = 0
            
            for i, chunk in enumerate(chunks):
                # Generate embedding using OpenAI
                response = self.openai_client.embeddings.create(
                    input=chunk,
                    model="text-embedding-ada-002"
                )
                embedding = response.data[0].embedding
                
                # Store in Chroma
                doc_id = f"{db_content.id}_{i}"
                self.collection.add(
                    embeddings=[embedding],
                    documents=[chunk],
                    metadatas=[{
                        "file_id": db_content.id,
                        "title": title,
                        "topic": topic,
                        "grade": grade,
                        "chunk_index": i
                    }],
                    ids=[doc_id]
                )
                chunk_count += 1
            
            return {"file_id": db_content.id, "chunks_processed": chunk_count}
            
        except Exception as e:
            db.rollback()
            raise Exception(f"Error uploading content: {str(e)}")
    
    def _split_content(self, content: str, chunk_size: int = 1000, overlap: int = 200):
        """Split content into chunks"""
        chunks = []
        words = content.split()
        
        for i in range(0, len(words), chunk_size - overlap):
            chunk = " ".join(words[i:i + chunk_size])
            if chunk.strip():
                chunks.append(chunk)
        
        return chunks if chunks else [content]