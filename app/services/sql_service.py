from openai import OpenAI
from sqlalchemy.orm import Session
from sqlalchemy import text
from app.config import settings
from app.models.database import ContentFile

class SQLService:
    def __init__(self):
        # Validate OpenAI API key
        if not settings.OPENAI_API_KEY:
            raise ValueError("OpenAI API key is required")
            
        self.openai_client = OpenAI(api_key=settings.OPENAI_API_KEY)
    
    def natural_language_query(self, db: Session, question: str):
        """Convert natural language to SQL and execute"""
        try:
            # Generate SQL query using OpenAI
            sql_query = self._generate_sql(question)
            
            # Execute the query safely
            result = self._execute_safe_query(db, sql_query)
            
            # Format the response
            formatted_response = self._format_response(question, result)
            
            return {
                "question": question,
                "sql_query": sql_query,
                "result": formatted_response
            }
            
        except Exception as e:
            return {
                "question": question,
                "sql_query": None,
                "result": f"I apologize, but I couldn't process your query: {str(e)}"
            }
    
    def _generate_sql(self, question: str):
        """Generate SQL query from natural language"""
        schema_info = """
        Table: content_files
        Columns:
        - id (INTEGER, PRIMARY KEY)
        - title (VARCHAR(255))
        - topic (VARCHAR(100))
        - grade (INTEGER)
        - content (TEXT)
        - created_at (TIMESTAMP)
        """
        
        system_prompt = f"""
You are a SQL expert. Convert the natural language question to a safe SQL query.

Database Schema:
{schema_info}

Rules:
- Only use SELECT statements
- Use proper SQL syntax for PostgreSQL
- Do not use DELETE, UPDATE, INSERT, DROP, or any DDL/DML operations
- Use COUNT, GROUP BY, ORDER BY as needed
- Return only the SQL query without any explanation

Example questions and queries:
- "What topics are covered in Grade 5?" -> SELECT DISTINCT topic FROM content_files WHERE grade = 5;
- "How many files are uploaded?" -> SELECT COUNT(*) FROM content_files;
- "What grades are available?" -> SELECT DISTINCT grade FROM content_files ORDER BY grade;
"""

        try:
            response = self.openai_client.chat.completions.create(
                model="gpt-3.5-turbo",
                messages=[
                    {"role": "system", "content": system_prompt},
                    {"role": "user", "content": question}
                ],
                max_tokens=200,
                temperature=0.1
            )
            
            sql_query = response.choices[0].message.content.strip()
            
            # Remove any markdown formatting
            if sql_query.startswith("```sql"):
                sql_query = sql_query[6:]
            if sql_query.endswith("```"):
                sql_query = sql_query[:-3]
            
            return sql_query.strip()
            
        except Exception as e:
            raise Exception(f"Error generating SQL: {str(e)}")
    
    def _execute_safe_query(self, db: Session, sql_query: str):
        """Execute SQL query safely"""
        # Basic safety checks
        unsafe_keywords = ['DELETE', 'UPDATE', 'INSERT', 'DROP', 'ALTER', 'CREATE', 'TRUNCATE']
        query_upper = sql_query.upper()
        
        for keyword in unsafe_keywords:
            if keyword in query_upper:
                raise Exception(f"Unsafe SQL operation detected: {keyword}")
        
        if not query_upper.strip().startswith('SELECT'):
            raise Exception("Only SELECT queries are allowed")
        
        try:
            result = db.execute(text(sql_query))
            return result.fetchall()
        except Exception as e:
            raise Exception(f"SQL execution error: {str(e)}")
    
    def _format_response(self, question: str, query_result):
        """Format query results into human-readable response"""
        if not query_result:
            return "No results found for your query."
        
        # Handle different types of results
        if len(query_result) == 1 and len(query_result[0]) == 1:
            # Single value result (like COUNT)
            return f"Result: {query_result[0][0]}"
        
        # Multiple results
        formatted_results = []
        for row in query_result:
            if len(row) == 1:
                formatted_results.append(str(row[0]))
            else:
                formatted_results.append(" | ".join(str(item) for item in row))
        
        return "\n".join(formatted_results)