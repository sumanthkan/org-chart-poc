# Org Chart POC

A dynamic organizational chart visualization and simulation tool powered by an AI Agent using the Model Context Protocol (MCP).

## 🚀 Getting Started

### Prerequisites
- **Python 3.9+**
- **Node.js 18+ & npm**
- **OpenAI API Key** (Required for the AI Agent)

---

### 1. Backend Setup

Navigate to the `backend` directory:
```bash
cd backend
```

**Create and Activate Virtual Environment:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
```

**Install Dependencies:**
```bash
pip install -r requirements.txt
```

**Configure Environment Variables:**
Create a `.env` file based on `.env.example`:
```bash
cp .env.example .env
```
Open `.env` and add your project keys:
- `OPENAI_API_KEY`: Required for the intelligent agent (gpt-4o).
- `GEMINI_API_KEY`: (Optional) Reserved for future use.

**Launch the Backend:**
```bash
python -m uvicorn app.main:app --reload
```
The server will start on `http://localhost:8000`. On the first run, it will automatically initialize the database and seed it with sample data.

---

### 2. Frontend Setup

Navigate to the `frontend` directory:
```bash
cd frontend
```

**Install Dependencies:**
```bash
npm install
```

**Launch the Frontend:**
```bash
npm run dev
```
The application will typically be available at `http://localhost:5173`.

---

## 🛠 Features

- **Dynamic Visualization**: Interactive hierarchical view using React Flow.
- **AI Agent Integration**: Chat with the org chart to find information or simulate changes.
- **"What-If" Simulations**: Move employees between managers in a temporary session state without altering the permanent database.
- **Self-Healing DB**: Automatic schema creation and seed data on startup.

## 📝 TODO

See the [TODO.md](./TODO.md) file for planned enhancements, including persistent chat history and UI animations.
