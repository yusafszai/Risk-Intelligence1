# 🧪 THE AUTONOMOUS AI SCIENTIST — FINAL ARCHITECTURE

This system is a self-evolving research laboratory designed to autonomously conduct scientific investigations, analyze datasets, and expand its own capabilities.

## 🏛 System Architecture

The AI Scientist is built on a modular, multi-agent architecture where specialized "brains" collaborate through a central core.

### 🧠 1. The Core Intelligence (`agent_core.py`)
- **Reasoning Loop**: Uses the "Think-Tool-Execute" pattern.
- **Self-Healing**: Automatically detects bugs in generated code and self-corrects up to 5 times.
- **Streaming Engine**: Real-time token streaming to the dashboard.
- **Tool Routing**: Dynamically decides when to use search, analysis, or evolutionary tools.

### 🧬 2. The Scientist Brain (`research.py`)
- **Scientific Method**: Formulates specific **Research Questions** and testable **Hypotheses** from high-level goals.
- **Experimental Design**: Plans multi-step procedures before writing code.
- **Synthesis Engine**: Converts raw terminal logs and data outputs into scientific conclusions.

### 🛠 3. The Scientific Toolkit (`tools/`)
- **`ds_tools.py`**: Automated data loading, statistics, and correlation analysis.
- **`ml_tools.py`**: Automated machine learning (Random Forests, Regressions, Clustering).
- **`viz_tools.py`**: Automated generation of exploratory data dashboards and plots.
- **`reporting_tools.py`**: Automatic generation of formal Markdown Research Reports.
- **`web_tools.py`**: Autonomous literature search and web scraping.

### 🧬 4. Evolution Engine (`evolution.py`)
- **Recursive Improvement**: The agent can inspect its own code, detect missing tools, and generate new Python modules to upgrade itself.

### 💾 5. Persistent Memory System (`memory.py`)
- **Conversation Store**: Long-term history maintenance.
- **Scientific Log**: A SQLite database stores every hypothesis, methodology, and result for future retrieval.

### 🌐 6. The Command Center (`server.py` + `static/`)
- **Premium Dashboard**: A dark-mode, glassmorphic UI with streaming chat and status updates.
- **Upload Portal**: Direct portal to feed datasets into the `data/` folder.
- **VS Code Bridge**: Real-time syncing—every script generated pops open in your VS Code instantly.

---

## 📂 Project Structure

```text
/agent
├── agent_core.py       # Main AI Engine
├── research.py         # Scientific Method Layer
├── evolution.py        # Self-Improvement Layer
├── planner.py          # Task Decomposition
├── memory.py           # SQLite Persistent Memory
├── server.py           # Flask API Gateway
├── tools/              # Scientific Tool Modules
│   ├── file_tools.py
│   ├── web_tools.py
│   ├── ds_tools.py
│   ├── ml_tools.py
│   ├── viz_tools.py
│   ├── reporting_tools.py
│   ├── db_tools.py
│   └── code_runner.py
├── data/               # Uploaded Research Data
├── generated_tools/    # Scientist's Code Output
├── static/             # Dashboard Frontend
└── start.sh            # One-click Lab Initialization
```

## 🚀 Future Missions
The system is now ready for:
1. **Credit Risk Analytics**: Detecting default patterns in loan portfolios.
2. **Anomaly Discovery**: Identifying fraud or outliers in transaction data.
3. **Recursive Evolution**: Asking the agent to "Evolve a tool for X" to constantly grow the lab.

**This is no longer a code assistant; it is an Autonomous Scientific Partner.**
