import chromadb
from openai import OpenAI
from app.config import settings
import os

class RAGService:
    def __init__(self):
        # Validate OpenAI API key
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key is required")
            
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
        
        # Ensure Chroma directory exists
        os.makedirs(settings.CHROMA_PERSIST_DIRECTORY, exist_ok=True)
        
        self.chroma_client = chromadb.PersistentClient(path=settings.CHROMA_PERSIST_DIRECTORY)
        
        # Get collection
        try:
            self.collection = self.chroma_client.get_collection("edurag_content")
        except Exception:
            self.collection = self.chroma_client.create_collection("edurag_content")
    
    def query_documents(self, question: str, persona: str = "friendly", grade_filter: int = None):
        """Query documents using RAG pipeline"""
        try:
            # Generate embedding for the question
            response = self.openai_client.embeddings.create(
                input=question,
                model="text-embedding-ada-002"
            )
            query_embedding = response.data[0].embedding
            
            # Prepare where clause for grade filtering
            where_clause = None
            if grade_filter:
                where_clause = {"grade": {"$eq": grade_filter}}
            
            # Query Chroma for relevant documents
            results = self.collection.query(
                query_embeddings=[query_embedding],
                n_results=5,
                where=where_clause
            )
            
            # Extract relevant documents
            documents = results['documents'][0] if results['documents'] else []
            metadatas = results['metadatas'][0] if results['metadatas'] else []
            
            # Generate response using OpenAI
            response_text = self._generate_response(question, documents, persona, metadatas)
            
            # Prepare sources
            sources = []
            for metadata in metadatas:
                sources.append({
                    "title": metadata.get("title", "Unknown"),
                    "topic": metadata.get("topic", "Unknown"),
                    "grade": metadata.get("grade", "Unknown")
                })
            
            return {
                "answer": response_text,
                "sources": sources,
                "confidence": min(1.0, len(documents) * 0.2)  # Simple confidence score
            }
            
        except Exception as e:
            raise Exception(f"Error in RAG query: {str(e)}")
    
    def _generate_response(self, question: str, documents: list, persona: str, metadatas: list):
        """Generate response using OpenAI with retrieved documents"""
        # Get persona prompt
        persona_prompt = settings.PERSONAS.get(persona, settings.PERSONAS["friendly"])
        
        # Prepare context from retrieved documents
        context = "\n\n".join([
            f"Document {i+1} (Topic: {metadatas[i].get('topic', 'Unknown')}, Grade: {metadatas[i].get('grade', 'Unknown')}):\n{doc}"
            for i, doc in enumerate(documents)
        ]) if documents else "No relevant documents found."
        
        # Construct system prompt
        system_prompt = f"""
{persona_prompt}

You are an educational AI tutor. Use the following educational content to answer the student's question accurately and appropriately for their grade level.

Educational Content:
{context}

Instructions:
- Base your answer primarily on the provided educational content
- If the content doesn't fully answer the question, acknowledge this and provide what information you can
- Explain concepts clearly and appropriately for the grade level mentioned in the documents
- If no relevant content is found, provide a general educational response but mention that specific curriculum content wasn't available
"""
        
        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                max_tokens=500,
                temperature=0.7
            )
            
            return response.choices[0].message.content.strip()
            
        except Exception as e:
            return f"I apologize, but I encountered an error while generating a response. Please try again later."