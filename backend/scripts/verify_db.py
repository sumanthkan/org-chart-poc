import sys
import os

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import SessionLocal
from app.models import Employee

def verify_db():
    db = SessionLocal()
    
    print("--- 1. Total Employee Count ---")
    total = db.query(Employee).count()
    print(f"Total: {total}\n")

    print("--- 2. Employees Per Level ---")
    employees = db.query(Employee).all()
    emp_dict = {e.id: e for e in employees}
    
    levels = {}
    def get_level(emp_id, visited):
        if emp_id in visited:
            return -1 # Cycle detected
        visited.add(emp_id)
        
        emp = emp_dict[emp_id]
        if emp.manager_id is None:
            return 1
        return 1 + get_level(emp.manager_id, visited)
        
    has_cycle = False
    for e in employees:
        lvl = get_level(e.id, set())
        if lvl == -1:
            has_cycle = True
            break
        levels[lvl] = levels.get(lvl, 0) + 1
        
    for k in sorted(levels.keys()):
        print(f"Level {k}: {levels[k]} employees")
    print()

    print("--- 3. Top 15 Sample Rows ---")
    for e in employees[:15]:
        print(f"ID:{e.id:3} | Name:{e.name:20} | Title:{e.title:25} | Dept:{e.department:12} | MgrID:{str(e.manager_id)}")
    print()

    print("--- 4. Employees with null manager_id ---")
    null_mgrs = [e for e in employees if e.manager_id is None]
    for e in null_mgrs:
        print(f"ID:{e.id} Name:{e.name} Title:{e.title}")
    print()

    print("--- 5. Invalid manager_ids ---")
    invalid_mgrs = [e for e in employees if e.manager_id is not None and e.manager_id not in emp_dict]
    if not invalid_mgrs:
        print("None found. All manager_ids are valid.")
    else:
        for e in invalid_mgrs:
            print(f"Employee {e.id} has invalid manager_id {e.manager_id}")
    print()

    print("--- 6. Cyclic reporting relationships ---")
    if has_cycle:
        print("YES - Cycle detected!")
    else:
        print("None found. Tree is strictly hierarchical.")

    db.close()

if __name__ == "__main__":
    verify_db()
