import sys
import os
import random

# Add the 'backend' dir to the Python path so we can import 'app'
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app.database import engine, Base, SessionLocal
from app.models import Employee

# Ensure the DB schema matches the models
Base.metadata.create_all(bind=engine)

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

def generate_employees():
    db = SessionLocal()
    
    db.query(Employee).delete()
    
    random.shuffle(NAMES)
    name_iter = iter(NAMES)
    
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

    # We need 10 directors total, right now we have 4*2=8. Add 2 more randomly to existing VPs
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
        director = directors[i % len(directors)] # spread evenly
        manager = Employee(name=next(name_iter), title=f"Manager", department=director.department, manager_id=director.id)
        db.add(manager)
        db.commit()
        db.refresh(manager)
        managers.append(manager)
        
    # 5. Level 5: 60 ICs
    for i in range(60):
        manager = managers[i % len(managers)] # spread evenly
        ic = Employee(name=next(name_iter), title=f"Staff Level", department=manager.department, manager_id=manager.id)
        db.add(ic)
    
    db.commit()
    print(f"Total employees correctly seeded: {db.query(Employee).count()}")
    db.close()

if __name__ == "__main__":
    generate_employees()
