"""
Server — Flask web server powering the agent dashboard.
Provides REST + SSE endpoints for chat, history, and model management.
"""
import os
import sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import json
import requests as http_requests
from flask import Flask, request, jsonify, Response, send_from_directory

from agent_core import AutonomousAgent

app = Flask(__name__, static_folder='static')
app.config['UPLOAD_FOLDER'] = 'data'
os.makedirs(app.config['UPLOAD_FOLDER'], exist_ok=True)
agent = AutonomousAgent(model="codellama")


# ── Static files ──────────────────────────────────────────────────

@app.route('/')
def index():
    return send_from_directory('static', 'index.html')


@app.route('/static/<path:path>')
def serve_static(path):
    return send_from_directory('static', path)


# ── Chat (Server-Sent Events) ────────────────────────────────────

@app.route('/api/chat', methods=['POST'])
def chat():
    data = request.json
    message = data.get('message', '').strip()
    conv_id = data.get('conv_id')

    if not message:
        return jsonify({"error": "Empty message"}), 400

    # Convert conv_id from string/None
    if conv_id is not None:
        try:
            conv_id = int(conv_id)
        except (ValueError, TypeError):
            conv_id = None

    def generate():
        for event in agent.chat(message, conv_id):
            yield f"data: {json.dumps(event)}\n\n"

    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/credit-score', methods=['POST'])
def credit_score():
    data = request.json or {}
    def generate():
        for event in agent._handle_risk_score(json.dumps(data), None):
            yield f"data: {json.dumps(event)}\n\n"
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/portfolio-analysis', methods=['POST'])
def portfolio_analysis():
    data = request.json or {}
    path = data.get('path', 'data/sample_loans.csv')
    def generate():
        for event in agent._handle_portfolio(path, None):
            yield f"data: {json.dumps(event)}\n\n"
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/risk-alerts', methods=['POST'])
def risk_alerts():
    data = request.json or {}
    path = data.get('path', 'data/sample_loans.csv')
    def generate():
        for event in agent._handle_alerts(path, None):
            yield f"data: {json.dumps(event)}\n\n"
    return Response(generate(), mimetype='text/event-stream')


@app.route('/api/upload', methods=['POST'])
def upload_file():
    if 'file' not in request.files:
        return jsonify({"success": False, "error": "No file part"}), 400
    file = request.files['file']
    if file.filename == '':
        return jsonify({"success": False, "error": "No selected file"}), 400
    
    filename = file.filename
    save_path = os.path.join(app.config['UPLOAD_FOLDER'], filename)
    file.save(save_path)
    
    # Notify the agent about the new file if needed (optional)
    # agent.memory.store_knowledge(f"Uploaded file: {filename}", f"Physical path: {save_path}", "local_upload")
    
    return jsonify({
        "success": True, 
        "message": f"File {filename} uploaded successfully to 'data/' folder.",
        "path": os.path.abspath(save_path)
    })


# ── Conversation History ──────────────────────────────────────────

@app.route('/api/history')
def history():
    conversations = agent.memory.get_all_conversations()
    return jsonify(conversations)


@app.route('/api/history/<int:conv_id>')
def get_conversation(conv_id):
    conv = agent.memory.get_conversation(conv_id)
    if conv:
        return jsonify(conv)
    return jsonify({"error": "Not found"}), 404


@app.route('/api/history/<int:conv_id>', methods=['DELETE'])
def delete_conversation(conv_id):
    agent.memory.delete_conversation(conv_id)
    return jsonify({"success": True})


# ── Self-Enhancement ──────────────────────────────────────────────

@app.route('/api/enhance', methods=['POST'])
def enhance():
    data = request.json
    topic = data.get('topic', '').strip()
    if not topic:
        return jsonify({"error": "No topic provided"}), 400

    def generate():
        yield f"data: {json.dumps({'type': 'status', 'content': f'🧠 Learning about: {topic}'})}\n\n"
        knowledge = agent._enhance_with_web(topic)
        yield f"data: {json.dumps({'type': 'knowledge', 'content': knowledge[:3000]})}\n\n"
        yield f"data: {json.dumps({'type': 'done'})}\n\n"

    return Response(generate(), mimetype='text/event-stream')


# ── Knowledge Base ────────────────────────────────────────────────

@app.route('/api/knowledge')
def knowledge():
    entries = agent.memory.get_all_knowledge()
    return jsonify(entries)


@app.route('/api/knowledge/search')
def search_knowledge():
    q = request.args.get('q', '')
    results = agent.memory.search_knowledge(q)
    return jsonify(results)


# ── Agent Status & Model Management ──────────────────────────────

@app.route('/api/vscode', methods=['POST'])
def open_vscode():
    from tools import file_tools
    data = request.json or {}
    path = data.get('path', agent.workspace)
    result = file_tools.open_in_vscode(path)
    return jsonify(result)


@app.route('/api/status')
def status():
    return jsonify(agent.get_status())


@app.route('/api/health')
def health():
    return jsonify({"status": "running", "version": "2.0.0"})


@app.route('/api/models')
def models():
    try:
        resp = http_requests.get("http://localhost:11434/api/tags", timeout=5)
        return jsonify(resp.json())
    except Exception:
        return jsonify({"error": "Cannot connect to Ollama"}), 500


@app.route('/api/model', methods=['POST'])
def set_model():
    data = request.json
    model = data.get('model', '').strip()
    if model:
        agent.model = model
        return jsonify({"success": True, "model": model})
    return jsonify({"error": "No model specified"}), 400


# ── Workspace Files ───────────────────────────────────────────────

@app.route('/api/files')
def list_files():
    from tools import file_tools
    result = file_tools.list_directory(agent.workspace)
    return jsonify(result)


@app.route('/api/files/<path:filename>')
def get_file(filename):
    from tools import file_tools
    filepath = os.path.join(agent.workspace, filename)
    result = file_tools.read_file(filepath)
    return jsonify(result)


# ── Main ──────────────────────────────────────────────────────────

if __name__ == '__main__':
    port = int(os.environ.get("PORT", 5001))
    app.run(debug=False, port=port, host='0.0.0.0')
