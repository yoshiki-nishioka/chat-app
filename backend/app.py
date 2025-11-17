from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS
from bedrock_client import BedrockClient
from datetime import datetime
import uuid
import os

app = Flask(__name__, static_folder='/app/frontend')
CORS(app)

# Initialize Bedrock client
bedrock_client = BedrockClient()

# In-memory storage for conversation history
# Format: {session_id: [{"role": "user/assistant", "content": "...", "timestamp": "..."}]}
conversation_history = {}

@app.route('/')
def index():
    """Serve the frontend index.html"""
    return send_from_directory(app.static_folder, 'index.html')

@app.route('/<path:path>')
def serve_static(path):
    """Serve static files (CSS, JS)"""
    return send_from_directory(app.static_folder, path)

@app.route('/api/chat', methods=['POST'])
def chat():
    """
    Handle chat requests
    Request body: {"message": "user message", "session_id": "session_id"}
    Response: {"response": "assistant response", "session_id": "session_id"}
    """
    try:
        data = request.get_json()

        if not data or 'message' not in data:
            return jsonify({"error": "Message is required"}), 400

        user_message = data['message']
        session_id = data.get('session_id', str(uuid.uuid4()))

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

        return jsonify({
            "response": assistant_response,
            "session_id": session_id
        })

    except Exception as e:
        import traceback
        print(f"Error in chat endpoint: {str(e)}")
        print(traceback.format_exc())
        return jsonify({"error": str(e)}), 500

@app.route('/api/history/<session_id>', methods=['GET'])
def get_history(session_id):
    """
    Get conversation history for a session
    Response: {"history": [{"role": "...", "content": "...", "timestamp": "..."}]}
    """
    try:
        if session_id not in conversation_history:
            return jsonify({"history": []})

        return jsonify({
            "history": conversation_history[session_id]
        })

    except Exception as e:
        print(f"Error in history endpoint: {str(e)}")
        return jsonify({"error": str(e)}), 500

@app.route('/api/clear/<session_id>', methods=['DELETE'])
def clear_history(session_id):
    """Clear conversation history for a session"""
    try:
        if session_id in conversation_history:
            del conversation_history[session_id]

        return jsonify({"message": "History cleared successfully"})

    except Exception as e:
        print(f"Error in clear endpoint: {str(e)}")
        return jsonify({"error": str(e)}), 500

if __name__ == '__main__':
    app.run(debug=True, host='0.0.0.0', port=5000)
