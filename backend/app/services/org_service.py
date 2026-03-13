from typing import Dict, Any, List
from sqlalchemy.orm import Session
from ..models import Employee

from . import session_store

def build_graph_data(employees: List[Employee], root_id: int = None, session_id: str = None) -> Dict[str, Any]:
    # 1. Map all employees for O(1) lookup
    emp_map = {e.id: e for e in employees}
    
    # Apply session overrides first
    overrides = session_store.get_session_overrides(session_id) if session_id else {}
    
    # Build adjacency list with overrides evaluated
    adj_list = {e.id: [] for e in employees}
    for e in employees:
        # Determine effective manager
        effective_manager_id = overrides.get(e.id, e.manager_id)
        if effective_manager_id and effective_manager_id in adj_list:
            adj_list[effective_manager_id].append(e.id)
            
    # 2. Traverse to collect nodes (either full graph or subtree)
    collected_ids = set()
    
    def traverse(current_id: int):
        if current_id in collected_ids:
            return
        collected_ids.add(current_id)
        for child_id in adj_list.get(current_id, []):
            traverse(child_id)
            
    if root_id is not None:
        if root_id not in emp_map:
            return None # Signal 404
        traverse(root_id)
    else:
        # Full chart: start from CEO (null manager)
        ceos = [e.id for e in employees if e.manager_id is None]
        for ceo_id in ceos:
            traverse(ceo_id)
            
    # 3. Format output based on the collected nodes
    nodes = []
    edges = []
    
    for e_id in collected_ids:
        emp = emp_map[e_id]
        effective_manager_id = overrides.get(emp.id, emp.manager_id)
        
        # Add node - cast ID to string as requested
        nodes.append({
            "id": str(emp.id),
            "label": emp.name,
            "title": emp.title,
            "department": emp.department,
            "manager_id": str(effective_manager_id) if effective_manager_id else None
        })
        
        # Add edge if the manager is also in the collected graph
        if effective_manager_id and effective_manager_id in collected_ids:
            edges.append({
                "source": str(effective_manager_id),
                "target": str(emp.id)
            })
            
    return {"nodes": nodes, "edges": edges}

def get_full_chart(db: Session, session_id: str = None) -> Dict[str, Any]:
    """Retrieves all employees and formats them as a graph."""
    employees = db.query(Employee).all()
    return build_graph_data(employees, session_id=session_id)

def get_employee_chart(db: Session, employee_id: int, session_id: str = None) -> Dict[str, Any]:
    """Retrieves an employee and all their descendants as a graph."""
    employees = db.query(Employee).all()
    return build_graph_data(employees, root_id=employee_id, session_id=session_id)
def generate_employees(db: Session):
    import random
    
    # 100 unique realistic names
    NAMES = [
        "James Smith", "Mary Johnson", "Robert Williams", "Patricia Brown", "John Jones", "Jennifer Garcia",
        "Michael Miller", "Linda Davis", "David Rodriguez", "Elizabeth Martinez", "William Hernandez", 
        "Barbara Lopez", "Richard Gonzalez", "Susan Wilson", "Joseph Anderson", "Jessica Thomas", 
        "Thomas Taylor", "Sarah Moore", "Charles Jackson", "Karen Martin", "Christopher Lee", "Nancy Perez",
        "Daniel Thompson", "Lisa White", "Matthew Harris", "Betty Sanchez", "Anthony Clark", "Margaret Ramirez",
        "Mark Lewis", "Sandra Robinson", "Donald Walker", "Ashley Young", "Steven Allen", "Kimberly King",
        "Paul Wright", "Emily Scott", "Andrew Torres", "Donna Nguyen", "Joshua Hill", "Michelle Flores",
        "Kenneth Green", "Carol Adams", "Kevin Nelson", "Amanda Baker", "Brian Hall", "Melissa Rivera",
        "George Campbell", "Deborah Mitchell", "Timothy Carter", "Stephanie Roberts", "Ronald Gomez", 
        "Rebecca Phillips", "Edward Evans", "Sharon Turner", "Jason Diaz", "Laura Parker", "Jeffrey Cruz",
        "Cynthia Edwards", "Ryan Collins", "Kathleen Reyes", "Jacob Stewart", "Amy Morris", "Gary Morales",
        "Shirley Murphy", "Nicholas Cook", "Angela Rogers", "Eric Gutierrez", "Helen Ortiz", "Jonathan Morgan",
        "Anna Cooper", "Stephen Peterson", "Brenda Bailey", "Larry Reed", "Pamela Kelly", "Justin Howard",
        "Nicole Ramos", "Scott Kim", "Emma Cox", "Brandon Ward", "Samantha Richardson", "Benjamin Watson",
        "Katherine Brooks", "Samuel Chavez", "Christine Wood", "Gregory James", "Debra Bennett", "Frank Gray",
        "Rachel Mendoza", "Alexander Ruiz", "Catherine Hughes", "Patrick Price", "Virginia Alvarez", 
        "Raymond Castillo", "Ruth Sanders", "Jack Patel", "Janice Myers", "Dennis Long", "Judy Ross", 
        "Jerry Foster", "Maria Coleman", "Peter Washington", "Kelly Butler", "Jeremy Simmons", 
        "Tyler Foster", "Aaron Gonzales", "Henry Bryant", "Diana Alexander", "Kyle Russell",
        "Frances Griffin", "Louis Hayes", "Ann Myers", "Sean Ford", "Jean Hamilton"
    ]
    
    db.query(Employee).delete()
    
    names_copy = list(NAMES)
    random.shuffle(names_copy)
    name_iter = iter(names_copy)
    
    # 1. Level 1: CEO
    ceo = Employee(name=next(name_iter), title="Chief Executive Officer", department="Executive", manager_id=None)
    db.add(ceo)
    db.commit()
    db.refresh(ceo)
    
    # 2. Level 2: 4 VPs
    departments = ["Engineering", "Sales", "Marketing", "Operations"]
    vps = []
    for dep in departments:
        vp = Employee(name=next(name_iter), title=f"VP of {dep}", department=dep, manager_id=ceo.id)
        db.add(vp)
        db.commit()
        db.refresh(vp)
        vps.append(vp)
        
    # 3. Level 3: 10 Directors (2-3 per VP)
    directors = []
    for vp in vps:
        num_dirs = 2
        for _ in range(num_dirs):
            director = Employee(name=next(name_iter), title=f"Director of {vp.department}", department=vp.department, manager_id=vp.id)
            db.add(director)
            db.commit()
            db.refresh(director)
            directors.append(director)

    for _ in range(2):
        vp = random.choice(vps)
        director = Employee(name=next(name_iter), title=f"Director of {vp.department}", department=vp.department, manager_id=vp.id)
        db.add(director)
        db.commit()
        db.refresh(director)
        directors.append(director)

    # 4. Level 4: 25 Managers
    managers = []
    for i in range(25):
        director = directors[i % len(directors)]
        manager = Employee(name=next(name_iter), title=f"Manager", department=director.department, manager_id=director.id)
        db.add(manager)
        db.commit()
        db.refresh(manager)
        managers.append(manager)
        
    # 5. Level 5: 60 ICs
    for i in range(60):
        manager = managers[i % len(managers)]
        ic = Employee(name=next(name_iter), title=f"Staff Level", department=manager.department, manager_id=manager.id)
        db.add(ic)
    
    db.commit()
    return db.query(Employee).count()
