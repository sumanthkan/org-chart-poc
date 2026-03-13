import { orgApi } from './api';

export const chatApi = {
  sendMessage: async (sessionId, message) => {
    // Keep consistent with the orgApi setup mapping to localhost:8000
    const response = await fetch('http://localhost:8000/api/chat', {
        method: 'POST',
        headers: {
            'Content-Type': 'application/json'
        },
        body: JSON.stringify({
            session_id: sessionId,
            message: message
        })
    });
    
    if (!response.ok) {
        throw new Error('Network response was not ok');
    }
    
    return await response.json();
  }
};
