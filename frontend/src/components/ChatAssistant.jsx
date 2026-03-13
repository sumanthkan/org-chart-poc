import React, { useState, useEffect, useRef } from 'react';
import { Send, Bot, User, Loader2 } from 'lucide-react';
import { chatApi } from '../chatApi';

export function ChatAssistant({ sessionId, onChartUpdate }) {
  const [messages, setMessages] = useState([]);
  const [inputVal, setInputVal] = useState('');
  const [isLoading, setIsLoading] = useState(false);
  const messagesEndRef = useRef(null);

  // Initial greeting
  useEffect(() => {
    setMessages([
      {
        id: 'msg-0',
        role: 'assistant',
        content: "Hi there! I'm your Org Chart Assistant. Try asking me to 'show org chart', 'move [Person A] to [Person B]', or 'give me some insights'."
      }
    ]);
  }, []);

  // Auto-scroll to bottom of chat
  useEffect(() => {
    messagesEndRef.current?.scrollIntoView({ behavior: "smooth" });
  }, [messages, isLoading]);

  const handleSend = async () => {
    const query = inputVal.trim();
    if (!query || isLoading) return;

    // Add user message to history immediately
    const userMsg = {
        id: `msg-${Date.now()}`,
        role: 'user',
        content: query
    };
    setMessages(prev => [...prev, userMsg]);
    setInputVal('');
    setIsLoading(true);

    try {
      const result = await chatApi.sendMessage(sessionId, query);
      
      // Handle the text/metric answer bubble securely
      const assistantMsg = {
          id: `msg-${Date.now() + 1}`,
          role: 'assistant',
          content: result.answer
      };
      
      setMessages(prev => [...prev, assistantMsg]);
      
      // Triger Graph Update if returned from POST 
      // (This updates App.jsx state to pipe new nodes to React Flow)
      if (result.render_type === 'graph' && result.data && result.data.nodes) {
          onChartUpdate(result.data);
      }
      
    } catch (err) {
      console.error("Chat API Error:", err);
      // Append an error message bubble
      setMessages(prev => [...prev, {
          id: `msg-${Date.now() + 2}`,
          role: 'assistant',
          content: 'Oops! I had trouble reaching the server. Please check your connection and try again.',
          isError: true
      }]);
    } finally {
      setIsLoading(false);
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === 'Enter') {
      handleSend();
    }
  };

  return (
    <div className="chat-widget">
      <div className="chat-header">
        <Bot size={20} className="icon-bot" />
        <span>Org Assistant</span>
      </div>
      
      <div className="chat-messages">
        {messages.map((m) => (
          <div key={m.id} className={`chat-bubble-wrapper ${m.role === 'user' ? 'user' : 'assistant'}`}>
            <div className={`chat-bubble ${m.role} ${m.isError ? 'error-bubble' : ''}`}>
               {m.role === 'assistant' && <Bot size={14} className="bubble-icon" />}
               {m.role === 'user' && <User size={14} className="bubble-icon" />}
               <span style={{ whiteSpace: 'pre-line' }}>{m.content}</span>
            </div>
          </div>
        ))}
        
        {isLoading && (
          <div className="chat-bubble-wrapper assistant">
            <div className="chat-bubble assistant typing">
               <Loader2 size={14} className="bubble-icon spin-icon" />
               <span>Thinking...</span>
            </div>
          </div>
        )}
        <div ref={messagesEndRef} />
      </div>
      
      <div className="chat-input-area">
        <input 
          type="text" 
          placeholder="Ask a question..." 
          value={inputVal}
          onChange={(e) => setInputVal(e.target.value)}
          onKeyDown={handleKeyDown}
          disabled={isLoading}
        />
        <button onClick={handleSend} disabled={!inputVal.trim() || isLoading} className="send-btn">
          <Send size={18} />
        </button>
      </div>
    </div>
  );
}
