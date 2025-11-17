import './ChatMessage.css'

function ChatMessage({ message }) {
  const { role, content, timestamp } = message
  const isUser = role === 'user'

  const formatTime = (timestamp) => {
    const date = new Date(timestamp)
    return date.toLocaleTimeString('ja-JP', {
      hour: '2-digit',
      minute: '2-digit'
    })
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
    </div>
  )
}

export default ChatMessage
