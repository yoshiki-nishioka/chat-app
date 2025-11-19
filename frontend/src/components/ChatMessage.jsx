import { useState } from 'react'
import './ChatMessage.css'

function ChatMessage({ message }) {
  const { role, content, timestamp } = message
  const isUser = role === 'user'
  const [copied, setCopied] = useState(false)

  const formatTime = (timestamp) => {
    const date = new Date(timestamp)
    return date.toLocaleTimeString('ja-JP', {
      hour: '2-digit',
      minute: '2-digit'
    })
  }

  const handleCopy = async () => {
    try {
      await navigator.clipboard.writeText(content)
      setCopied(true)
      setTimeout(() => setCopied(false), 2000)
    } catch (err) {
      console.error('Failed to copy:', err)
    }
  }

  return (
    <div className={`message ${isUser ? 'user-message' : 'assistant-message'}`}>
      <div className="message-header">
        <span className="message-role">
          {isUser ? 'あなた' : 'AI'}
        </span>
        <span className="message-time">
          {formatTime(timestamp)}
        </span>
      </div>
      <div className="message-content">
        {content}
      </div>
      <button
        className={`copy-button ${isUser ? 'copy-button-user' : 'copy-button-assistant'}`}
        onClick={handleCopy}
        aria-label="メッセージをコピー"
      >
        {copied ? '✓ コピー済み' : 'コピー'}
      </button>
    </div>
  )
}

export default ChatMessage
