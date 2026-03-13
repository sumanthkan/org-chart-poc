import sys
import os
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_chat():
    session_id = "test-session-999"

    queries_to_test = [
        "show org chart",
        "show org chart for Andrew Torres",
        "can you display only Andrew Torres graph?",
        "show subtree for Sean Ford",
        "show team under Mary Johnson"
    ]
    
    for i, q in enumerate(queries_to_test):
        print(f"--- 1.{i} tool: show_org_chart ---")
        resp = client.post("/api/chat", json={"session_id": session_id, "message": q})
        print(f"Request: {q}")
        data = resp.json()
        print(f"Answer: {data['answer']}")
        print(f"Render Type: {data['render_type']}")
        print(f"Graph nodes count: {len(data['data']['nodes']) if 'data' in data and 'nodes' in data['data'] else 0}\n")

    print("--- 2. tool: org_insights ---")
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "give me some insights"})
    print("Request: give me some insights")
    data = resp.json()
    print(f"Answer:\n{data['answer']}")
    print(f"Render Type: {data['render_type']}")
    print(f"Data: {json.dumps(data['data'])}\n")

    print("--- 3. tool: span_of_control ---")
    # Finding a VP from DB to query, Let's assume 'Mary Johnson' is CEO, and 'Matthew Harris' is a VP based on Phase 1 output
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "span of control of Mary Johnson"})
    print("Request: span of control of Mary Johnson")
    data = resp.json()
    print(f"Answer: {data['answer']}")
    print(f"Render Type: {data['render_type']}\n")

    print("--- 4. tool: count_subordinates ---")
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "count subordinates of Matthew Harris"})
    print("Request: count subordinates of Matthew Harris")
    data = resp.json()
    print(f"Answer: {data['answer']}")
    print(f"Render Type: {data['render_type']}\n")

    print("--- 5a. tool: move_employee (Valid Move) ---")
    # We will pretend to move a known Director 'Sean Ford' from 'Matthew Harris' to 'Virginia Alvarez'
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "move Sean Ford to Virginia Alvarez"})
    print("Request: move Sean Ford to Virginia Alvarez")
    data = resp.json()
    print(f"Answer: {data['answer']}")
    print(f"Render Type: {data['render_type']}")
    
    # Verify the override
    # Verify Sean Ford's manager by looking him up in the returned nodes
    nodes = data['data']['nodes']
    sean = next((n for n in nodes if n["label"] == "Sean Ford"), None)
    virginia = next((n for n in nodes if n["label"] == "Virginia Alvarez"), None)
    print(f"Verification -> Sean Ford's manager_id is now {sean['manager_id']}, Virginia's id is {virginia['id']}\n")

    print("--- 5b. tool: move_employee (Invalid: Move self to self) ---")
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "move Sean Ford to Sean Ford"})
    print("Request: move Sean Ford to Sean Ford")
    data = resp.json()
    print(f"Answer: {data['answer']}\n")

    print("--- 5c. tool: move_employee (Invalid: Move manager under their own descendant) ---")
    # Try to move CEO (Mary Johnson) under VP (Virginia Alvarez)
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "move Mary Johnson to Virginia Alvarez"})
    print("Request: move Mary Johnson to Virginia Alvarez")
    data = resp.json()
    print(f"Answer: {data['answer']}\n")

    print("--- 5d. tool: move_employee (Invalid: Unknown names) ---")
    resp = client.post("/api/chat", json={"session_id": session_id, "message": "move Batman to Superman"})
    print("Request: move Batman to Superman")
    data = resp.json()
    print(f"Answer: {data['answer']}\n")

if __name__ == "__main__":
    test_chat()
