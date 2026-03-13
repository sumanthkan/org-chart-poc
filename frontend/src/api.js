import axios from 'axios';

// Ensure this maps to the local FastAPI port
const API_BASE_URL = 'http://localhost:8000/api';

export const orgApi = {
  getChart: async (sessionId) => {
    const url = sessionId ? `${API_BASE_URL}/chart?session_id=${sessionId}` : `${API_BASE_URL}/chart`;
    const response = await axios.get(url);
    return response.data;
  },
  
  getEmployeeSubtree: async (employeeId) => {
    const response = await axios.get(`${API_BASE_URL}/chart/${employeeId}`);
    return response.data;
  }
};
