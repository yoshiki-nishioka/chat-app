from fastapi import FastAPI, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel
from typing import Optional, List
from datetime import datetime
from bedrock_client import BedrockClient
import uuid

app = FastAPI(title="Bedrock Chat API")

# CORS設定
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize Bedrock client
bedrock_client = BedrockClient()

# In-memory storage for conversation history
conversation_history = {}

# Pydantic models
class ChatRequest(BaseModel):
    message: str
    session_id: Optional[str] = None

class ChatResponse(BaseModel):
    response: str
    session_id: str

class Message(BaseModel):
    role: str
    content: str
    timestamp: str

class HistoryResponse(BaseModel):
    history: List[Message]

class ClearResponse(BaseModel):
    message: str

# API endpoints
@app.post("/api/chat", response_model=ChatResponse)
async def chat(request: ChatRequest):
    """
    Handle chat requests
    """
    try:
        user_message = request.message
        session_id = request.session_id or str(uuid.uuid4())

        # Initialize session if it doesn't exist
        if session_id not in conversation_history:
            conversation_history[session_id] = []

        # Add user message to history
        timestamp = datetime.now().isoformat()
        user_msg = {
            "role": "user",
            "content": user_message,
            "timestamp": timestamp
        }
        conversation_history[session_id].append(user_msg)

        # Prepare messages for Bedrock (only role and content)
        messages_for_bedrock = [
            {"role": msg["role"], "content": msg["content"]}
            for msg in conversation_history[session_id]
        ]

        # Get response from Bedrock
        assistant_response = bedrock_client.generate_response(messages_for_bedrock)

        # Add assistant message to history
        assistant_msg = {
            "role": "assistant",
            "content": assistant_response,
            "timestamp": datetime.now().isoformat()
        }
        conversation_history[session_id].append(assistant_msg)

        return ChatResponse(
            response=assistant_response,
            session_id=session_id
        )

    except Exception as e:
        print(f"Error in chat endpoint: {str(e)}")
        import traceback
        print(traceback.format_exc())
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/history/{session_id}", response_model=HistoryResponse)
async def get_history(session_id: str):
    """
    Get conversation history for a session
    """
    try:
        if session_id not in conversation_history:
            return HistoryResponse(history=[])

        return HistoryResponse(
            history=[Message(**msg) for msg in conversation_history[session_id]]
        )

    except Exception as e:
        print(f"Error in history endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

@app.delete("/api/clear/{session_id}", response_model=ClearResponse)
async def clear_history(session_id: str):
    """Clear conversation history for a session"""
    try:
        if session_id in conversation_history:
            del conversation_history[session_id]

        return ClearResponse(message="History cleared successfully")

    except Exception as e:
        print(f"Error in clear endpoint: {str(e)}")
        raise HTTPException(status_code=500, detail=str(e))

# Health check endpoint
@app.get("/health")
async def health_check():
    """Health check endpoint for container orchestration"""
    return {"status": "healthy"}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=5000)
