// API base URL
const API_BASE_URL = 'http://localhost:5000/api';

// Session management
let sessionId = localStorage.getItem('sessionId') || null;

// DOM elements
const chatContainer = document.getElementById('chatContainer');
const messageInput = document.getElementById('messageInput');
const sendBtn = document.getElementById('sendBtn');
const clearBtn = document.getElementById('clearBtn');

// Initialize the app
document.addEventListener('DOMContentLoaded', () => {
    // Load conversation history if session exists
    if (sessionId) {
        loadHistory();
    }

    // Event listeners
    sendBtn.addEventListener('click', sendMessage);
    clearBtn.addEventListener('click', clearHistory);

    messageInput.addEventListener('keypress', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    // Auto-resize textarea
    messageInput.addEventListener('input', () => {
        messageInput.style.height = 'auto';
        messageInput.style.height = messageInput.scrollHeight + 'px';
    });
});

/**
 * Send a message to the API
 */
async function sendMessage() {
    const message = messageInput.value.trim();

    if (!message) return;

    // Disable input while processing
    setInputState(false);

    // Display user message
    displayMessage(message, 'user');

    // Clear input
    messageInput.value = '';
    messageInput.style.height = 'auto';

    // Show loading indicator
    const loadingElement = showLoading();

    try {
        // Call API
        const response = await fetch(`${API_BASE_URL}/chat`, {
            method: 'POST',
            headers: {
                'Content-Type': 'application/json',
            },
            body: JSON.stringify({
                message: message,
                session_id: sessionId
            })
        });

        if (!response.ok) {
            throw new Error('API request failed');
        }

        const data = await response.json();

        // Update session ID
        if (data.session_id) {
            sessionId = data.session_id;
            localStorage.setItem('sessionId', sessionId);
        }

        // Remove loading indicator
        loadingElement.remove();

        // Display assistant response
        displayMessage(data.response, 'assistant');

    } catch (error) {
        console.error('Error:', error);
        loadingElement.remove();
        displayMessage('エラーが発生しました。もう一度お試しください。', 'assistant');
    } finally {
        setInputState(true);
        messageInput.focus();
    }
}

/**
 * Display a message in the chat container
 */
function displayMessage(content, role) {
    // Remove welcome message if it exists
    const welcomeMessage = chatContainer.querySelector('.welcome-message');
    if (welcomeMessage) {
        welcomeMessage.remove();
    }

    const messageDiv = document.createElement('div');
    messageDiv.className = `message ${role}`;

    const timestamp = new Date().toLocaleTimeString('ja-JP', {
        hour: '2-digit',
        minute: '2-digit'
    });

    messageDiv.innerHTML = `
        <div class="message-content">
            <div class="message-text">${escapeHtml(content)}</div>
            <div class="message-timestamp">${timestamp}</div>
        </div>
    `;

    chatContainer.appendChild(messageDiv);
    scrollToBottom();
}

/**
 * Show loading indicator
 */
function showLoading() {
    const loadingDiv = document.createElement('div');
    loadingDiv.className = 'message assistant';
    loadingDiv.innerHTML = `
        <div class="loading">
            <div class="loading-dots">
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
                <div class="loading-dot"></div>
            </div>
            <span>考え中...</span>
        </div>
    `;
    chatContainer.appendChild(loadingDiv);
    scrollToBottom();
    return loadingDiv;
}

/**
 * Load conversation history
 */
async function loadHistory() {
    try {
        const response = await fetch(`${API_BASE_URL}/history/${sessionId}`);

        if (!response.ok) {
            throw new Error('Failed to load history');
        }

        const data = await response.json();

        if (data.history && data.history.length > 0) {
            // Clear welcome message
            chatContainer.innerHTML = '';

            // Display all messages from history
            data.history.forEach(msg => {
                displayMessage(msg.content, msg.role);
            });
        }
    } catch (error) {
        console.error('Error loading history:', error);
    }
}

/**
 * Clear conversation history
 */
async function clearHistory() {
    if (!sessionId) {
        chatContainer.innerHTML = '<div class="welcome-message"><p>こんにちは！何でも聞いてください。</p></div>';
        return;
    }

    if (!confirm('会話履歴をクリアしますか?')) {
        return;
    }

    try {
        await fetch(`${API_BASE_URL}/clear/${sessionId}`, {
            method: 'DELETE'
        });

        // Clear local storage and session
        localStorage.removeItem('sessionId');
        sessionId = null;

        // Clear chat container
        chatContainer.innerHTML = '<div class="welcome-message"><p>こんにちは！何でも聞いてください。</p></div>';

    } catch (error) {
        console.error('Error clearing history:', error);
        alert('履歴のクリアに失敗しました。');
    }
}

/**
 * Set input state (enabled/disabled)
 */
function setInputState(enabled) {
    messageInput.disabled = !enabled;
    sendBtn.disabled = !enabled;
}

/**
 * Scroll to bottom of chat container
 */
function scrollToBottom() {
    chatContainer.scrollTop = chatContainer.scrollHeight;
}

/**
 * Escape HTML to prevent XSS
 */
function escapeHtml(text) {
    const div = document.createElement('div');
    div.textContent = text;
    return div.innerHTML;
}
