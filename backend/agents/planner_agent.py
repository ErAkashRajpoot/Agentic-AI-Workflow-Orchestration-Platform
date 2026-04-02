"""
planner_agent.py
-----------------
The Planner Agent — decomposes a user's high-level goal into
an ordered list of subtasks, each assigned to a specific agent.

This is a LangGraph node function, not a standalone agent class.
It writes the plan into AgentState["plan"].
"""

import json
import re
from typing import Dict, Any

from langchain_core.prompts import ChatPromptTemplate
from langchain_core.output_parsers import StrOutputParser

from config.llm_config import get_llm
from engine.state import AgentState
from utils.logger import log_info, log_error


PLANNER_PROMPT = ChatPromptTemplate.from_messages([
    ("system", """You are a task planning expert. Your job is to decompose a user's goal into a clear, ordered list of subtasks.

AVAILABLE AGENTS:
- researcher: Gathers information, performs research, produces structured insights
- analysis: Deep reasoning, comparisons, data interpretation, recommendations
- code_writer: Writes, debugs, optimizes, and explains code
- summarizer: Creates concise summaries from large text

RULES:
1. Break the goal into 2-6 subtasks (no more than 6).
2. Each task must specify which agent should handle it.
3. Order tasks logically — research before analysis, analysis before coding, summarize at the end.
4. Each task description must be specific and actionable.
5. Return ONLY valid JSON — no markdown, no explanation, no code blocks.

OUTPUT FORMAT (strict JSON array):
[
  {{"id": "task_1", "description": "...", "agent": "researcher"}},
  {{"id": "task_2", "description": "...", "agent": "analysis"}},
  {{"id": "task_3", "description": "...", "agent": "summarizer"}}
]"""),
    ("human", "{input}"),
])


def parse_plan_json(raw_output: str) -> list:
    """
    Parse the LLM's plan output into a list of dicts.
    Handles common LLM output issues (markdown fences, extra text).
    """
    # Strip markdown code fences if present
    cleaned = raw_output.strip()
    cleaned = re.sub(r'^```(?:json)?\s*', '', cleaned)
    cleaned = re.sub(r'\s*```$', '', cleaned)
    cleaned = cleaned.strip()

    # Try to extract JSON array from the output
    # Sometimes LLMs add explanation text before/after the JSON
    json_match = re.search(r'\[.*\]', cleaned, re.DOTALL)
    if json_match:
        cleaned = json_match.group(0)

    try:
        plan = json.loads(cleaned)
        if not isinstance(plan, list):
            raise ValueError("Plan must be a JSON array")

        # Validate and normalize each task
        valid_agents = {"researcher", "analysis", "code_writer", "summarizer"}
        normalized = []
        for i, task in enumerate(plan):
            normalized.append({
                "id": task.get("id", f"task_{i+1}"),
                "description": task.get("description", ""),
                "agent": task.get("agent", "researcher") if task.get("agent") in valid_agents else "researcher",
                "status": "pending",
                "result": None,
                "tool_calls": [],
            })
        return normalized

    except (json.JSONDecodeError, ValueError) as e:
        log_error(f"Failed to parse plan JSON: {e}\nRaw output: {raw_output[:200]}")
        # Fallback: create a single research task
        return [{
            "id": "task_1",
            "description": raw_output[:200] if raw_output else "Research the topic",
            "agent": "researcher",
            "status": "pending",
            "result": None,
            "tool_calls": [],
        }]


def planner_node(state: AgentState) -> dict:
    """
    LangGraph node: Takes user input, generates a task plan.
    Writes the plan into state["plan"].
    """
    user_input = state["user_input"]
    log_info(f"Planner: Decomposing goal: {user_input[:80]}...")

    llm = get_llm(temperature=0.2)
    chain = PLANNER_PROMPT | llm | StrOutputParser()

    # Attempt up to 3 times to get valid JSON
    for attempt in range(3):
        try:
            raw_output = chain.invoke({"input": user_input})
            plan = parse_plan_json(raw_output)
            if plan:
                log_info(f"Planner: Generated {len(plan)} tasks (attempt {attempt+1})")
                return {"plan": plan}
        except Exception as e:
            log_error(f"Planner attempt {attempt+1} failed: {e}")

    # Final fallback
    log_error("Planner: All attempts failed, using fallback single task")
    return {
        "plan": [{
            "id": "task_1",
            "description": user_input,
            "agent": "researcher",
            "status": "pending",
            "result": None,
            "tool_calls": [],
        }]
    }
