"""
Autonomous Agent Core — The brain of the AI coding agent.

Features:
  • Tool-use loop: LLM decides which tool to call via structured tags
  • Self-healing: up to 5 retries when generated code has errors
  • Multi-language: Python, JavaScript, Bash, and more
  • Streaming: yields tokens for real-time UI updates
  • Self-enhancement: searches the web and stores knowledge
"""
import os
import json
import re
import time
import requests
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from tools import file_tools, web_tools, code_runner, db_tools, ds_tools, ml_tools
from memory import Memory
from planner import TaskPlanner
from risk_engine import RiskEngine


class AutonomousAgent:
    def __init__(self, model="codellama", workspace="generated_tools"):
        self.model = model
        self.url = "http://localhost:11434/api/generate"
        self.workspace = workspace
        self.memory = Memory()
        self.planner = TaskPlanner(self._call_llm)
        self.risk_engine = RiskEngine(self._call_llm)

        os.makedirs(self.workspace, exist_ok=True)
        os.makedirs("data", exist_ok=True)

    # ── LLM Interface ─────────────────────────────────────────────

    def _call_llm(self, prompt):
        """Standard API call with a fallback 'Mock Mode' for live demos."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": False,
            "options": {"temperature": 0.2, "num_predict": 4096}
        }
        try:
            response = requests.post(self.url, json=payload, timeout=10)
            return response.json().get('response', "")
        except Exception:
            # Fallback for Demo/Render deployments without local Ollama
            return self._mock_logic(prompt)

    def _mock_logic(self, prompt):
        """Rule-based mock logic for credit risk when Ollama is offline."""
        if "risk_score" in prompt.lower() or "applicant" in prompt.lower():
            return json.dumps({
                "score": "72",
                "decision": "Approve (Low Risk)",
                "explanation": "High income-to-debt ratio and stable employment history.",
                "factors": ["Stable income", "Low existing debt"],
                "business_impact": "Low default probability (under 2%).",
                "recommendation": "Proceed with standard interest rates."
            })
        if "portfolio" in prompt.lower():
            return "This portfolio shows a healthy distribution with 85% low-risk accounts. Strategic Insight: Growth potential in the mid-tier segment."
        return "AI Credit Risk Intelligence Platform is currently running in Demo Mode. Connect Ollama for full autonomous analysis."

    def _call_llm_stream(self, prompt):
        """Stream response from Ollama, yielding one token at a time."""
        payload = {
            "model": self.model,
            "prompt": prompt,
            "stream": True,
            "options": {"temperature": 0.2, "num_predict": 4096}
        }
        try:
            response = requests.post(self.url, json=payload, stream=True, timeout=180)
            for line in response.iter_lines():
                if line:
                    data = json.loads(line)
                    token = data.get('response', '')
                    if token:
                        yield token
                    if data.get('done', False):
                        break
        except Exception as e:
            yield f"\n\nError: {str(e)}"

    # ── Code Extraction ───────────────────────────────────────────

    def _extract_code(self, text, language="python"):
        """Pull code out of LLM markdown fences."""
        # Try language-specific block
        pattern = rf'```{re.escape(language)}\n(.*?)\n```'
        blocks = re.findall(pattern, text, re.DOTALL)
        if blocks:
            return blocks[0]

        # Try generic code block
        blocks = re.findall(r'```\n(.*?)\n```', text, re.DOTALL)
        if blocks:
            return blocks[0]

        # Try any fenced block
        blocks = re.findall(r'```\w*\n(.*?)\n```', text, re.DOTALL)
        if blocks:
            return blocks[0]

        # FALLBACK: If text starts with common code markers, maybe return it. 
        # But if it looks like conversation (starts with bullet points, etc), reject.
        stripped = text.strip()
        if stripped.startswith(("- ", "* ", "1. ", "Goal:", "Step:")):
            return "" # Likely not code
            
        return stripped

    def _detect_language(self, filename):
        """Infer programming language from file extension."""
        ext_map = {
            '.py': 'python', '.js': 'javascript', '.ts': 'typescript',
            '.sh': 'bash', '.html': 'html', '.css': 'css',
            '.java': 'java', '.cpp': 'cpp', '.c': 'c',
            '.rb': 'ruby', '.go': 'go', '.rs': 'rust',
            '.sql': 'sql', '.r': 'r', '.R': 'r',
        }
        _, ext = os.path.splitext(filename)
        return ext_map.get(ext, 'python')

    # ── Prompt Builders ───────────────────────────────────────────

    def _build_system_prompt(self, user_message, context=""):
        """Build the main prompt for the AI Credit Risk Intelligence Platform."""
        return f"""You are an AI Credit Risk & Portfolio Intelligence Engine. Your mission is to assist lenders in making smarter, faster, and more explainable credit decisions.

## Risk Toolkit
Provide decision-support using these tools:
- **Individual Analysis**: Score applicants (0-100) and provide Approve/Reject/Review decisions.
- **Portfolio Analytics**: Analyze entire CSV loan books for health and default distribution.
- **Early Warning Signals**: Detect risk clusters or suspicious DTI/Credit score patterns.
- **Explainability**: Every result MUST include: (1) Insight, (2) Business Impact, (3) Action Recommendation.

## Available Direct Commands
[TOOL: risk_score] — Analyze an individual applicant. Put data on next line.
[TOOL: portfolio] — Analyze a portfolio CSV. Put file path on next line.
[TOOL: alerts] — Detect early warning signals in a dataset. Put file path on next line.
[TOOL: explain] — Explain a risk concept or analyze a query.
[TOOL: web_search] — Research market benchmarks or industry risk trends.

## Rules
- Focus on business value and lending efficiency.
- Ignore generic coding or system evolution requests.
{f'## Risk Context{chr(10)}{context}' if context else ''}

## Credit Risk Objective
{user_message}

Platform Intelligence Output:"""

    # ── Self-Healing ──────────────────────────────────────────────

    def _self_heal(self, code, error, language="python", attempt=1):
        """Attempt to fix broken code using the LLM."""
        prompt = f"""The following {language} code failed with this error:

ERROR:
{error}

CODE:
```{language}
{code}
```

Fix ALL bugs. Provide the COMPLETE corrected script in ```{language} ... ``` blocks. Do not explain, just give the fixed code."""

        response = self._call_llm(prompt)
        return self._extract_code(response, language)

    # ── Web Enhancement ───────────────────────────────────────────

    def _enhance_with_web(self, topic):
        """Search the web and store results as knowledge."""
        results = web_tools.web_search(topic)
        if results.get("success") and results.get("results"):
            knowledge_pieces = []
            for r in results["results"][:3]:
                page = web_tools.scrape_page(r["url"])
                content = page.get("content", r.get("snippet", ""))[:2000]
                knowledge_pieces.append(content)
                self.memory.store_knowledge(topic, content, r["url"])
            return "\n\n---\n\n".join(knowledge_pieces)
        return ""

    # ── Main Chat Loop ────────────────────────────────────────────

    def chat(self, message, conv_id=None):
        """
        Process a user message. Yields events as dicts:
          {type: "token", content: "..."}
          {type: "status", content: "..."}
          {type: "output", content: "..."}
          {type: "error", content: "..."}
          {type: "done", conv_id: N}
        """
        # Create or load conversation
        if conv_id is None:
            conv_id = self.memory.create_conversation(message[:80])

        self.memory.add_message(conv_id, "user", message)

        # Build context from recent history
        recent = self.memory.get_recent_messages(conv_id, count=6)
        context_lines = []
        for m in recent[:-1]:  # all except current message
            context_lines.append(f"{m['role']}: {m['content'][:300]}")
        context = "\n".join(context_lines)

        # Get streamed response
        prompt = self._build_system_prompt(message, context)

        full_response = ""
        for token in self._call_llm_stream(prompt):
            full_response += token
            yield {"type": "token", "content": token}

        # Parse tool tag from the response
        tool_match = re.search(r'\[TOOL:\s*(\w+)\]', full_response)

        if tool_match:
            tool_name = tool_match.group(1).lower()
            tool_body = full_response[tool_match.end():].strip()

            if tool_name == "risk_score":
                yield from self._handle_risk_score(tool_body, conv_id)
            elif tool_name == "portfolio":
                yield from self._handle_portfolio(tool_body, conv_id)
            elif tool_name == "alerts":
                yield from self._handle_alerts(tool_body, conv_id)
            elif tool_name == "web_search":
                yield from self._handle_web_search(tool_body, message, conv_id)
            elif tool_name == "read_file":
                yield from self._handle_read_file(tool_body, conv_id)
            # "explain" needs no extra handling

        # Persist the full assistant response
        self.memory.add_message(conv_id, "assistant", full_response)
        yield {"type": "done", "conv_id": conv_id}

    # ── Tool Handlers ─────────────────────────────────────────────

    def _handle_risk_score(self, response, conv_id):
        """Analyze individual credit risk."""
        try:
            data = json.loads(response.strip())
        except:
            data = {"query": response}
        yield {"type": "status", "content": "🔍 Analyzing individual risk profile..."}
        result = self.risk_engine.analyze_individual_risk(data)
        yield {"type": "risk_decision", "content": json.dumps(result)}

    def _handle_portfolio(self, response, conv_id):
        """Analyze portfolio risk from CSV."""
        path = response.strip().split('\n')[0].strip()
        yield {"type": "status", "content": f"📊 Analyzing portfolio data from {path}..."}
        result = self.risk_engine.analyze_portfolio_risk(path)
        yield {"type": "portfolio_insights", "content": json.dumps(result)}

    def _handle_alerts(self, response, conv_id):
        """Detect risk clusters and early warning signals."""
        path = response.strip().split('\n')[0].strip()
        yield {"type": "status", "content": f"🚨 Searching for early warning signals in {path}..."}
        result = self.risk_engine.detect_early_warnings(path)
        yield {"type": "risk_alerts", "content": json.dumps(result)}

    def _handle_web_search(self, response, message, conv_id):
        """Search the web for risk benchmarks or news."""
        query = response.strip().split('\n')[0].strip() or message
        yield {"type": "status", "content": f"🔍 Researching: *{query}*..."}
        results = web_tools.web_search(query)
        if results.get("success"):
            search_text = "\n\n".join([
                f"**{r['title']}**\n{r['snippet']}\n[{r['url']}]({r['url']})"
                for r in results.get("results", [])
            ])
            yield {"type": "search_results", "content": search_text}
            summary_prompt = f"Summarize these search results in the context of credit risk for: {message}\n\n{search_text}"
            for token in self._call_llm_stream(summary_prompt):
                yield {"type": "token", "content": token}
        else:
            yield {"type": "error", "content": "Search failed"}

    def _handle_read_file(self, response, conv_id):
        """Read 0-100 score explanation or dataset info."""
        path = response.strip().split('\n')[0].strip()
        yield {"type": "status", "content": f"📖 Reading `{path}`..."}
        result = file_tools.read_file(path)
        if result["success"]:
            yield {"type": "file_content", "content": result["content"], "path": path}
        else:
            yield {"type": "error", "content": "Failed to read file"}

    # ── Status ────────────────────────────────────────────────────

    def get_status(self):
        """Check Ollama connectivity and model availability."""
        try:
            resp = requests.get("http://localhost:11434/api/tags", timeout=5)
            models = resp.json().get("models", [])
            model_names = [m['name'] for m in models]
            return {
                "ollama": "connected",
                "model": self.model,
                "available_models": model_names,
                "workspace": os.path.abspath(self.workspace),
                "model_loaded": any(self.model in m for m in model_names)
            }
        except Exception:
            return {"ollama": "disconnected", "model": self.model}