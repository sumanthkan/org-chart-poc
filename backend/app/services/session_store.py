from typing import Dict, Optional

# In-memory dictionary to store session-specific overrides.
# Structure:
# {
#    "session_id_123": {
#        employee_id (int): overridden_manager_id (int or None)
#    }
# }
_store: Dict[str, Dict[int, Optional[int]]] = {}

def get_session_overrides(session_id: str) -> Dict[int, Optional[int]]:
    """Returns the override dictionary for a given session."""
    return _store.get(session_id, {})

def set_override(session_id: str, employee_id: int, new_manager_id: Optional[int]) -> None:
    """Sets a manager override for a specific employee in a session."""
    if session_id not in _store:
        _store[session_id] = {}
    _store[session_id][employee_id] = new_manager_id

def clear_session(session_id: str) -> None:
    """Removes all overrides for a given session."""
    if session_id in _store:
        del _store[session_id]
