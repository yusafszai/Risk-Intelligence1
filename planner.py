"""
Task Planner — Decomposes complex requirements into ordered sub-tasks.
Uses the LLM to break down work, then the agent executes each step.
"""
import json
import re


class TaskPlanner:
    def __init__(self, llm_call_fn):
        self.llm_call = llm_call_fn

    def decompose(self, requirement):
        """Break a complex requirement into ordered sub-tasks."""
        prompt = f"""You are a task planning AI. Break down this requirement into ordered sub-tasks.
Each sub-task should be a concrete, actionable step.

Requirement: {requirement}

Respond ONLY with a JSON array of objects, each with:
- "step": step number (integer)
- "description": what to do
- "tool": which tool to use (one of: "write_code", "read_file", "write_file", "web_search", "run_code", "database", "none")

Example:
[
  {{"step": 1, "description": "Research best practices", "tool": "web_search"}},
  {{"step": 2, "description": "Create the main script", "tool": "write_code"}},
  {{"step": 3, "description": "Test the script", "tool": "run_code"}}
]

JSON:"""

        response = self.llm_call(prompt)

        # Extract JSON from the response
        try:
            json_match = re.search(r'\[.*\]', response, re.DOTALL)
            if json_match:
                tasks = json.loads(json_match.group())
                return {"success": True, "tasks": tasks}
        except (json.JSONDecodeError, AttributeError):
            pass

        # Fallback: wrap entire requirement as a single task
        return {
            "success": True,
            "tasks": [{"step": 1, "description": requirement, "tool": "write_code"}]
        }

    def summarize_progress(self, tasks, completed_count):
        """Generate a progress summary."""
        total = len(tasks)
        return {
            "total": total,
            "completed": completed_count,
            "remaining": total - completed_count,
            "progress_pct": round((completed_count / total) * 100) if total > 0 else 0,
            "current_step": tasks[completed_count] if completed_count < total else None
        }
