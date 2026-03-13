"""
mcp_server.py — MCP tool definitions. Single source of truth.

All tool business logic delegates to tool_functions.py.
Tools log their execution to the console so you can see the MCP call chain.

Log format:  MCP TOOL EXECUTED: <tool_name>
"""

import logging
from typing import Dict, Any, Optional
from mcp.server.fastmcp import FastMCP

from .services.tool_functions import (
    tool_show_org_chart,
    tool_move_employee,
    tool_count_subordinates,
    tool_span_of_control,
    tool_org_insights,
)
from .database import SessionLocal

logger = logging.getLogger(__name__)

# Setup FastMCP Server
mcp = FastMCP("OrgChart-POC-Agent")


@mcp.tool()
def show_org_chart(session_id: str, emp_name: Optional[str] = None) -> Dict[str, Any]:
    """
    Shows the organizational chart either for the whole company, or an entire subtree
    starting from a specific employee.

    Args:
        session_id: The unique identifier for the user session (required).
        emp_name: Optional name of the root employee to center the chart around.
    """
    logger.info("MCP TOOL EXECUTED: show_org_chart (emp_name=%s)", emp_name)
    db = SessionLocal()
    try:
        return tool_show_org_chart(db, session_id, emp_name)
    except Exception as e:
        logger.error("show_org_chart failed: %s", e)
        return {"answer": str(e), "render_type": "text", "data": {}}
    finally:
        db.close()


@mcp.tool()
def move_employee(session_id: str, emp_name: str, mgr_name: str) -> Dict[str, Any]:
    """
    Temporarily moves an employee to report to a new manager inside the current session.

    Args:
        session_id: The unique identifier for the user session (required).
        emp_name: The full name of the employee to move.
        mgr_name: The full name of the new manager they should report to.
    """
    logger.info("MCP TOOL EXECUTED: move_employee (emp=%s → mgr=%s)", emp_name, mgr_name)
    db = SessionLocal()
    try:
        return tool_move_employee(db, session_id, emp_name, mgr_name)
    except Exception as e:
        logger.error("move_employee failed: %s", e)
        return {"answer": str(e), "render_type": "text", "data": {}}
    finally:
        db.close()


@mcp.tool()
def count_subordinates(session_id: str, emp_name: str) -> Dict[str, Any]:
    """
    Counts BOTH the direct and indirect subordinates under a specific employee.

    Args:
        session_id: The unique identifier for the user session (required).
        emp_name: The employee name to query against.
    """
    logger.info("MCP TOOL EXECUTED: count_subordinates (emp_name=%s)", emp_name)
    db = SessionLocal()
    try:
        return tool_count_subordinates(db, session_id, emp_name)
    except Exception as e:
        logger.error("count_subordinates failed: %s", e)
        return {"answer": str(e), "render_type": "text", "data": {}}
    finally:
        db.close()


@mcp.tool()
def span_of_control(session_id: str, emp_name: str) -> Dict[str, Any]:
    """
    Counts ONLY the direct reports under a specific employee.

    Args:
        session_id: The unique identifier for the user session (required).
        emp_name: The employee name to query against.
    """
    logger.info("MCP TOOL EXECUTED: span_of_control (emp_name=%s)", emp_name)
    db = SessionLocal()
    try:
        return tool_span_of_control(db, session_id, emp_name)
    except Exception as e:
        logger.error("span_of_control failed: %s", e)
        return {"answer": str(e), "render_type": "text", "data": {}}
    finally:
        db.close()


@mcp.tool()
def org_insights(session_id: str) -> Dict[str, Any]:
    """
    Returns high level metrics about the organization such as total headcount,
    levels of hierarchy, and the manager with the most direct reports.

    Args:
        session_id: The unique identifier for the user session (required).
    """
    logger.info("MCP TOOL EXECUTED: org_insights")
    db = SessionLocal()
    try:
        return tool_org_insights(db, session_id)
    except Exception as e:
        logger.error("org_insights failed: %s", e)
        return {"answer": str(e), "render_type": "text", "data": {}}
    finally:
        db.close()
