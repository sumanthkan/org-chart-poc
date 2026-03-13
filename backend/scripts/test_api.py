import sys
import os
import json

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def run_tests():
    print("--- GET /api/health ---")
    resp = client.get("/api/health")
    print(f"Status: {resp.status_code}")
    print(f"Body: {resp.json()}\n")

    print("--- GET /api/chart (Full) ---")
    resp = client.get("/api/chart")
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"Nodes count: {len(data['nodes'])}")
        print(f"Edges count: {len(data['edges'])}")
        print("Sample node:")
        print(json.dumps(data['nodes'][0], indent=2))
        print("Sample edge:")
        print(json.dumps(data['edges'][0] if data['edges'] else {}, indent=2))
    print()

    print("--- GET /api/chart/2 (Subtree for VP) ---")
    resp = client.get("/api/chart/2")
    print(f"Status: {resp.status_code}")
    if resp.status_code == 200:
        data = resp.json()
        print(f"Nodes count: {len(data['nodes'])}")
        print(f"Edges count: {len(data['edges'])}")
        print("Sample node:")
        print(json.dumps(data['nodes'][0], indent=2))
    print()

    print("--- GET /api/chart/999 (Invalid ID) ---")
    resp = client.get("/api/chart/999")
    print(f"Status: {resp.status_code}")
    print(f"Body: {resp.json()}\n")

if __name__ == "__main__":
    run_tests()
