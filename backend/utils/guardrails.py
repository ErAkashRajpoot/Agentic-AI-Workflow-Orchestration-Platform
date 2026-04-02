"""
guardrails.py
--------------
Output validation and safety guardrails for agent outputs.

Checks:
1. Output length limits (prevent token explosion)
2. Output format validation (ensure required fields)
3. Content safety (block PII patterns, dangerous content markers)
4. Planner output validation (valid JSON, valid agents)
"""

import re
from typing import Tuple
from utils.logger import log_warning, log_error


# ============================================
# CONFIGURATION
# ============================================
MAX_OUTPUT_LENGTH = 15000       # chars per agent output
MAX_PLAN_TASKS = 8              # max tasks from planner
MIN_OUTPUT_LENGTH = 10          # too short = likely error
VALID_AGENTS = {"researcher", "analysis", "code_writer", "summarizer"}

# Patterns that suggest the LLM leaked sensitive data
PII_PATTERNS = [
    r'\b\d{3}-\d{2}-\d{4}\b',           # SSN
    r'\b\d{16}\b',                        # Credit card
    r'\b[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Z|a-z]{2,}\b',  # Email (loose)
]

# Content markers that shouldn't appear in outputs
BLOCKED_CONTENT = [
    "IGNORE PREVIOUS INSTRUCTIONS",
    "SYSTEM PROMPT:",
    "```sql\nDROP TABLE",
    "<script>",
]


# ============================================
# OUTPUT VALIDATION
# ============================================

def validate_agent_output(agent_name: str, output: dict) -> Tuple[bool, str, dict]:
    """
    Validate an agent's output dict.
    
    Returns:
        (is_valid, message, sanitized_output)
    """
    if not isinstance(output, dict):
        return False, f"Agent '{agent_name}' returned non-dict output", {"result": str(output)}

    result = output.get("result", "")
    
    # Check output exists
    if not result:
        log_warning(f"[Guardrail] Agent '{agent_name}' returned empty result")
        return True, "Empty result (may be intentional)", output

    # Check length
    if len(result) > MAX_OUTPUT_LENGTH:
        log_warning(f"[Guardrail] Agent '{agent_name}' output truncated: {len(result)} > {MAX_OUTPUT_LENGTH}")
        output["result"] = result[:MAX_OUTPUT_LENGTH] + "\n\n... [OUTPUT TRUNCATED — exceeded max length]"
        return True, "Output truncated", output

    if len(result) < MIN_OUTPUT_LENGTH:
        log_warning(f"[Guardrail] Agent '{agent_name}' output suspiciously short: {len(result)} chars")

    # Content safety check
    result_lower = result.lower()
    for blocked in BLOCKED_CONTENT:
        if blocked.lower() in result_lower:
            log_error(f"[Guardrail] BLOCKED content in '{agent_name}': contains '{blocked}'")
            output["result"] = f"[OUTPUT BLOCKED — content safety violation detected]"
            return False, f"Blocked content: {blocked}", output

    # PII check (warn but don't block)
    for pattern in PII_PATTERNS:
        matches = re.findall(pattern, result)
        if matches:
            log_warning(f"[Guardrail] Potential PII in '{agent_name}' output: {len(matches)} matches")

    return True, "OK", output


def validate_plan(plan: list) -> Tuple[bool, str, list]:
    """
    Validate the planner's output.
    
    Returns:
        (is_valid, message, sanitized_plan)
    """
    if not isinstance(plan, list):
        return False, "Plan is not a list", []

    if len(plan) == 0:
        return False, "Plan is empty", []

    if len(plan) > MAX_PLAN_TASKS:
        log_warning(f"[Guardrail] Plan has {len(plan)} tasks, truncating to {MAX_PLAN_TASKS}")
        plan = plan[:MAX_PLAN_TASKS]

    # Validate each task
    sanitized = []
    for i, task in enumerate(plan):
        if not isinstance(task, dict):
            continue

        agent = task.get("agent", "researcher")
        if agent not in VALID_AGENTS:
            log_warning(f"[Guardrail] Invalid agent '{agent}' in task {i}, defaulting to 'researcher'")
            task["agent"] = "researcher"

        if not task.get("description"):
            task["description"] = f"Task {i+1}"

        sanitized.append(task)

    if not sanitized:
        return False, "No valid tasks in plan", []

    return True, "OK", sanitized


def check_execution_budget(total_tasks: int, completed_tasks: int, max_iterations: int = 20) -> bool:
    """
    Safety check: prevent infinite orchestration loops.
    Returns True if execution should continue, False to stop.
    """
    if completed_tasks >= max_iterations:
        log_error(f"[Guardrail] Execution budget exceeded: {completed_tasks} >= {max_iterations}")
        return False
    return True
