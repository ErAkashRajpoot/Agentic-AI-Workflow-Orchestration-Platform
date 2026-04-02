"""
validation.py
--------------
Functions to validate incoming JSON payloads from the frontend.
Ensures the flow structure is correct before building the pipeline.
"""

from typing import Tuple, Dict, Any


def validate_flow_payload(payload: Dict[str, Any]) -> Tuple[bool, str]:
    """
    Validate the frontend flow JSON.
    Returns:
        (True, "") if valid
        (False, "error message") if invalid
    """

    if not payload:
        return False, "Empty payload."

    if "prompt" not in payload or not payload["prompt"].strip():
        return False, "Missing or empty 'prompt'."

    if "agents" not in payload or not isinstance(payload["agents"], list) or not payload["agents"]:
        return False, "'agents' must be a non-empty list."

    if "mode" in payload and payload["mode"] not in ["sequential", "parallel"]:
        return False, "Invalid 'mode'. Must be 'sequential' or 'parallel'."

    # Check that each agent has 'agent' key
    for idx, agent_entry in enumerate(payload["agents"]):
        if not isinstance(agent_entry, dict) or "agent" not in agent_entry:
            return False, f"Agent at index {idx} is missing 'agent' key."

    return True, ""
