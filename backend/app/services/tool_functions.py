"""
tool_functions.py — Business logic for MCP tools.

These functions are called exclusively by mcp_server.py.
They interact with org_service.py and session_store.py.
No direct imports from agent_service.py or mcp_client.py.

This module exists to break the circular dependency:
  OLD: mcp_server.py → agent_service.py (tool_* functions) → everything
  NEW: mcp_server.py → tool_functions.py → org_service.py, session_store.py
"""

from typing import Dict, Any, Optional
from sqlalchemy.orm import Session

from .. import models
from . import org_service, session_store


def get_employee_by_name(db: Session, name: str):
    """Fuzzy search for an employee by name."""
    return db.query(models.Employee).filter(
        models.Employee.name.ilike(f"%{name.strip()}%")
    ).first()


def _build_adj_list(db: Session, session_id: str):
    """Build an adjacency list respecting session overrides."""
    employees = db.query(models.Employee).all()
    overrides = session_store.get_session_overrides(session_id) if session_id else {}
    adj_list = {e.id: [] for e in employees}
    for e in employees:
        eff_mgr = overrides.get(e.id, e.manager_id)
        if eff_mgr and eff_mgr in adj_list:
            adj_list[eff_mgr].append(e.id)
    return employees, overrides, adj_list


def tool_show_org_chart(db: Session, session_id: str, emp_name: Optional[str] = None) -> Dict[str, Any]:
    if emp_name:
        emp = get_employee_by_name(db, emp_name)
        if not emp:
            return {"answer": f"Could not find employee '{emp_name}'", "render_type": "text", "data": {}}
        chart_data = org_service.get_employee_chart(db, emp.id, session_id=session_id)
        ans = f"Here is the organization chart for {emp.name} and their team."
    else:
        chart_data = org_service.get_full_chart(db, session_id=session_id)
        ans = "Here is the current organization chart."

    return {"answer": ans, "render_type": "graph", "data": chart_data}


def tool_move_employee(db: Session, session_id: str, emp_name: str, mgr_name: str) -> Dict[str, Any]:
    emp = get_employee_by_name(db, emp_name)
    mgr = get_employee_by_name(db, mgr_name)

    if not emp:
        return {"answer": f"Could not find employee '{emp_name}'", "render_type": "text", "data": {}}
    if not mgr:
        return {"answer": f"Could not find manager '{mgr_name}'", "render_type": "text", "data": {}}
    if emp.id == mgr.id:
        return {"answer": "An employee cannot report to themselves.", "render_type": "text", "data": {}}

    _, _, adj_list = _build_adj_list(db, session_id)

    # Cycle check — BFS down from emp to find mgr.id
    queue = list(adj_list.get(emp.id, []))
    while queue:
        curr = queue.pop(0)
        if curr == mgr.id:
            return {"answer": f"Invalid move: {mgr.name} currently reports to {emp.name}.", "render_type": "text", "data": {}}
        queue.extend(adj_list.get(curr, []))

    session_store.set_override(session_id, emp.id, mgr.id)
    updated_chart = org_service.get_full_chart(db, session_id=session_id)
    return {
        "answer": f"Successfully moved {emp.name} to report to {mgr.name} for this session.",
        "render_type": "graph",
        "data": updated_chart,
    }


def _count_reports_recursive(adj_list: dict, employee_id: int, include_indirect: bool) -> int:
    if not include_indirect:
        return len(adj_list.get(employee_id, []))
    count = 0
    def traverse(curr_id):
        nonlocal count
        for child_id in adj_list.get(curr_id, []):
            count += 1
            traverse(child_id)
    traverse(employee_id)
    return count


def tool_count_subordinates(db: Session, session_id: str, emp_name: str) -> Dict[str, Any]:
    emp = get_employee_by_name(db, emp_name)
    if not emp:
        return {"answer": f"Could not find employee '{emp_name}'", "render_type": "text", "data": {}}
    _, _, adj_list = _build_adj_list(db, session_id)
    count = _count_reports_recursive(adj_list, emp.id, include_indirect=True)
    return {
        "answer": f"{emp.name} has a total of {count} subordinates (direct and indirect).",
        "render_type": "metric",
        "data": {"employee": emp.name, "metric_name": "Total Subordinates", "value": count},
    }


def tool_span_of_control(db: Session, session_id: str, emp_name: str) -> Dict[str, Any]:
    emp = get_employee_by_name(db, emp_name)
    if not emp:
        return {"answer": f"Could not find employee '{emp_name}'", "render_type": "text", "data": {}}
    _, _, adj_list = _build_adj_list(db, session_id)
    count = _count_reports_recursive(adj_list, emp.id, include_indirect=False)
    return {
        "answer": f"{emp.name} has a span of control of {count} direct reports.",
        "render_type": "metric",
        "data": {"employee": emp.name, "metric_name": "Span of Control", "value": count},
    }


def tool_org_insights(db: Session, session_id: str) -> Dict[str, Any]:
    employees, _, adj_list = _build_adj_list(db, session_id)
    emp_map = {e.id: e for e in employees}
    total_headcount = len(employees)

    max_span = 0
    max_span_name = "N/A"
    for e_id, reports in adj_list.items():
        if len(reports) > max_span:
            max_span = len(reports)
            max_span_name = emp_map[e_id].name

    overrides = session_store.get_session_overrides(session_id) if session_id else {}
    ceos = [e.id for e in employees if overrides.get(e.id, e.manager_id) is None]
    max_level = 0

    def get_level(curr_id, current_level):
        nonlocal max_level
        if current_level > max_level:
            max_level = current_level
        for child_id in adj_list.get(curr_id, []):
            get_level(child_id, current_level + 1)

    for ceo_id in ceos:
        get_level(ceo_id, 1)

    return {
        "answer": (
            f"Organizational Insights:\n"
            f"- Total Headcount: {total_headcount}\n"
            f"- Total Hierarchy Levels: {max_level}\n"
            f"- Largest Span of Control: {max_span_name} ({max_span} reports)"
        ),
        "render_type": "metric",
        "data": {
            "headcount": total_headcount,
            "levels": max_level,
            "max_span_manager": max_span_name,
            "max_span_count": max_span,
        },
    }
