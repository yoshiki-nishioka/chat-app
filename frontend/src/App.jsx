import { useState, useEffect, useRef } from 'react'
import ChatMessage from './components/ChatMessage'
import ChatInput from './components/ChatInput'
import './App.css'

function App() {
  const [messages, setMessages] = useState([])
  const [sessionId, setSessionId] = useState(null)
  const [loading, setLoading] = useState(false)
  const messagesEndRef = useRef(null)

  const scrollToBottom = () => {
    messagesEndRef.current?.scrollIntoView({ behavior: 'smooth' })
  }

  useEffect(() => {
    scrollToBottom()
  }, [messages])

  const sendMessage = async (message) => {
    if (!message.trim()) return

    setLoading(true)

    // ユーザーメッセージを追加
    const userMsg = {
      role: 'user',
      content: message,
      timestamp: new Date().toISOString()
    }
    setMessages(prev => [...prev, userMsg])

    try {
      const response = await fetch('/api/chat', {
        method: 'POST',
        headers: {
          'Content-Type': 'application/json',
        },
        body: JSON.stringify({
          message,
          session_id: sessionId
        })
      })

      if (!response.ok) {
        throw new Error('Failed to send message')
      }

      const data = await response.json()

      // AIメッセージを追加
      const aiMsg = {
        role: 'assistant',
        content: data.response,
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, aiMsg])
      setSessionId(data.session_id)
    } catch (error) {
      console.error('Error:', error)
      // エラーメッセージを表示
      const errorMsg = {
        role: 'assistant',
        content: 'エラーが発生しました。もう一度お試しください。',
        timestamp: new Date().toISOString()
      }
      setMessages(prev => [...prev, errorMsg])
    } finally {
      setLoading(false)
    }
  }

  const clearHistory = async () => {
    if (!sessionId) {
      setMessages([])
      return
    }

    try {
      await fetch(`/api/clear/${sessionId}`, {
        method: 'DELETE'
      })
      setMessages([])
      setSessionId(null)
    } catch (error) {
      console.error('Error clearing history:', error)
    }
  }

  return (
    <div className="app">
      <header className="app-header">
        <h1>Bedrock Chat</h1>
        <button
          className="clear-button"
          onClick={clearHistory}
          disabled={messages.length === 0}
        >
          履歴をクリア
        </button>
      </header>

      <div className="chat-container">
        <div className="messages">
          {messages.map((msg, index) => (
            <ChatMessage key={index} message={msg} />
          ))}
          {loading && (
            <div className="loading-indicator">
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
              <span className="loading-dot"></span>
            </div>
          )}
          <div ref={messagesEndRef} />
        </div>
      </div>

      <ChatInput onSend={sendMessage} disabled={loading} />
    </div>
  )
}

export default App
