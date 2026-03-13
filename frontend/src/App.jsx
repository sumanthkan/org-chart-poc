import React, { useEffect, useState } from 'react';
import { OrgChart } from './components/OrgChart';
import { ChatAssistant } from './components/ChatAssistant';
import { orgApi } from './api';

function App() {
  const [chartData, setChartData] = useState(null);
  const [isLoading, setIsLoading] = useState(true);
  const [error, setError] = useState(null);
  const [sessionId, setSessionId] = useState('');

  // Setup stable session ID
  useEffect(() => {
     let sid = sessionStorage.getItem('org_chat_session_id');
     if (!sid) {
         sid = `sess_${Math.random().toString(36).substring(2, 9)}`;
         sessionStorage.setItem('org_chat_session_id', sid);
     }
     setSessionId(sid);
  }, []);

  // Fetch initial chart
  useEffect(() => {
    if (!sessionId) return;
    
    const fetchChart = async () => {
      try {
        setIsLoading(true);
        const data = await orgApi.getChart(sessionId);
        setChartData(data);
        setError(null);
      } catch (err) {
        console.error("Failed to fetch initial chart:", err);
        setError("Unable to load organization chart. Ensure backend is running.");
      } finally {
        setIsLoading(false);
      }
    };

    fetchChart();
  }, [sessionId]);

  const handleChartUpdate = (newData) => {
    setChartData(newData);
  };

  return (
    <div className="app-container">
      {/* Header Area */}
      <header className="app-header">
        <h1>Enterprise Organization Directory</h1>
      </header>
      
      {/* Main Content Area */}
      <main className="main-content">
        {isLoading && (
          <div className="status-overlay">
            <div className="spinner"></div>
            <p>Loading Organization Chart...</p>
          </div>
        )}
        
        {error && (
          <div className="status-overlay error">
            <p>{error}</p>
            <button onClick={() => window.location.reload()} className="retry-btn">
              Retry
            </button>
          </div>
        )}
        
        {!isLoading && !error && chartData && (
          <OrgChart initialData={chartData} />
        )}
      </main>

      {/* Chat Assistant Widget */}
      {sessionId && (
        <ChatAssistant 
          sessionId={sessionId} 
          onChartUpdate={handleChartUpdate} 
        />
      )}
    </div>
  );
}

export default App;
