/*  ═══════════════════════════════════════════════════
    AI Agent Dashboard — Frontend Logic
    Handles chat, streaming, markdown, syntax highlighting,
    conversation management, and model switching.
    ═══════════════════════════════════════════════════ */

// ── State ─────────────────────────────────────────
let currentConvId = null;
let isStreaming = false;

const $ = (sel) => document.querySelector(sel);
const $$ = (sel) => document.querySelectorAll(sel);

// ── DOM References ────────────────────────────────
const messagesEl = $('#messages');
const messagesContainer = $('#messagesContainer');
const inputEl = $('#messageInput');
const sendBtn = $('#sendBtn');
const newChatBtn = $('#newChatBtn');
const convListEl = $('#conversationList');
const topbarTitle = $('#topbarTitle');
const statusDot = $('.status-dot');
const statusText = $('.status-text');
const modelSelect = $('#modelSelect');
const sidebarToggle = $('#sidebarToggle');
const enhanceBtn = $('#enhanceBtn');
const uploadBtn = $('#uploadBtn');
const demoBtn = $('#demoBtn');
const fileInput = $('#fileInput');
const welcome = $('#welcome');

// ── Marked Configuration ──────────────────────────
marked.setOptions({
    breaks: true,
    gfm: true,
    highlight: function (code, lang) {
        if (lang && hljs.getLanguage(lang)) {
            return hljs.highlight(code, { language: lang }).value;
        }
        return hljs.highlightAuto(code).value;
    }
});

// ── Initialize ────────────────────────────────────
document.addEventListener('DOMContentLoaded', () => {
    checkStatus();
    loadConversations();
    loadModels();
    setInterval(checkStatus, 15000);    // poll status every 15s

    // Auto-resize textarea
    inputEl.addEventListener('input', autoResize);

    // Send on Enter
    inputEl.addEventListener('keydown', (e) => {
        if (e.key === 'Enter' && !e.shiftKey) {
            e.preventDefault();
            sendMessage();
        }
    });

    sendBtn.addEventListener('click', sendMessage);
    newChatBtn.addEventListener('click', startNewChat);
    sidebarToggle.addEventListener('click', toggleSidebar);
    enhanceBtn.addEventListener('click', showEnhanceModal);

    vscodeBtn.addEventListener('click', async () => {
        const resp = await fetch('/api/vscode', { method: 'POST' });
        const result = await resp.json();
        if (!result.success) alert(result.error);
    });

    uploadBtn.addEventListener('click', () => {
        fileInput.click();
    });

    demoBtn.addEventListener('click', () => {
        inputEl.value = "Run a comprehensive risk analysis on our sample portfolio: data/sample_loans.csv";
        sendMessage();
    });

    fileInput.addEventListener('change', async (e) => {
        const file = e.target.files[0];
        if (!file) return;

        const formData = new FormData();
        formData.append('file', file);

        addStatusMessage(`📤 Uploading ${file.name}...`);

        try {
            const resp = await fetch('/api/upload', {
                method: 'POST',
                body: formData
            });
            const result = await resp.json();
            if (result.success) {
                addStatusMessage(`✅ ${file.name} uploaded to /data folder.`);
                // Optionally send a message to the agent to let it know
                inputEl.value = `I have uploaded ${file.name}. Please confirm you can see it in the data/ folder.`;
                sendMessage();
            } else {
                addStatusMessage(`❌ Upload failed: ${result.error}`);
            }
        } catch (err) {
            addStatusMessage(`❌ Upload error: ${err.message}`);
        }
    });

    // Model change
    modelSelect.addEventListener('change', async () => {
        const model = modelSelect.value;
        await fetch('/api/model', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ model })
        });
    });
});

// ── Status Check ──────────────────────────────────
async function checkStatus() {
    try {
        const resp = await fetch('/api/status');
        const data = await resp.json();
        if (data.ollama === 'connected') {
            statusDot.className = 'status-dot connected';
            statusText.textContent = data.model_loaded ? `${data.model} ready` : `${data.model} (not found)`;
        } else {
            statusDot.className = 'status-dot disconnected';
            statusText.textContent = 'Ollama offline';
        }
    } catch {
        statusDot.className = 'status-dot disconnected';
        statusText.textContent = 'Disconnected';
    }
}

// ── Load Models ───────────────────────────────────
async function loadModels() {
    try {
        const resp = await fetch('/api/models');
        const data = await resp.json();
        const models = data.models || [];
        if (models.length > 0) {
            modelSelect.innerHTML = models
                .map(m => `<option value="${m.name}" ${m.name.startsWith('codellama') ? 'selected' : ''}>${m.name}</option>`)
                .join('');
        }
    } catch {
        // Keep default option
    }
}

// ── Conversations ─────────────────────────────────
async function loadConversations() {
    try {
        const resp = await fetch('/api/history');
        const convs = await resp.json();
        convListEl.innerHTML = '';
        convs.forEach(c => {
            const div = document.createElement('div');
            div.className = `conv-item${c.id === currentConvId ? ' active' : ''}`;
            div.innerHTML = `
                <span class="conv-title">${escapeHtml(c.title)}</span>
                <button class="conv-delete" title="Delete" onclick="event.stopPropagation(); deleteConversation(${c.id})">✕</button>
            `;
            div.addEventListener('click', () => loadConversation(c.id));
            convListEl.appendChild(div);
        });
    } catch {
        // Ignore
    }
}

async function loadConversation(convId) {
    try {
        const resp = await fetch(`/api/history/${convId}`);
        const data = await resp.json();
        currentConvId = convId;
        topbarTitle.textContent = data.title || 'Conversation';

        // Clear messages and hide welcome
        messagesEl.innerHTML = '';
        if (welcome) welcome.style.display = 'none';

        // Render stored messages
        data.messages.forEach(m => {
            if (m.role === 'user') {
                appendUserMessage(m.content);
            } else {
                appendAssistantMessage(m.content);
            }
        });

        loadConversations();
        scrollToBottom();
    } catch {
        // Ignore
    }
}

async function deleteConversation(convId) {
    await fetch(`/api/history/${convId}`, { method: 'DELETE' });
    if (convId === currentConvId) {
        startNewChat();
    }
    loadConversations();
}

function startNewChat() {
    currentConvId = null;
    messagesEl.innerHTML = '';
    topbarTitle.textContent = 'New Conversation';

    // Re-add welcome
    messagesEl.innerHTML = `
        <div class="welcome" id="welcome">
            <div class="welcome-icon">💼</div>
            <h2>AI Credit Risk Intelligence Platform</h2>
            <p>Analyze risk. Detect patterns. Make smarter decisions.<br>A specialized engine for lending, fintech, and risk intelligence.</p>
            <div class="welcome-chips">
                <button class="chip" onclick="sendQuick('Score this applicant: Age 30, Income 60k, Existing Loans 0, DTI 0.25')">🟢 Single Scoring</button>
                <button class="chip" onclick="sendQuick('Run portfolio audit: data/sample_loans.csv')">🟡 Portfolio Audit</button>
                <button class="chip" onclick="sendQuick('Identify risk alerts in: data/sample_loans.csv')">🔴 Risk Alerts</button>
            </div>
        </div>
    `;
    loadConversations();
}

// ── Send Message ──────────────────────────────────
function sendQuick(text) {
    inputEl.value = text;
    sendMessage();
}

async function sendMessage() {
    const message = inputEl.value.trim();
    if (!message || isStreaming) return;

    isStreaming = true;
    sendBtn.disabled = true;
    inputEl.value = '';
    inputEl.style.height = 'auto';

    // Hide welcome
    const w = $('#welcome');
    if (w) w.style.display = 'none';

    // Add user bubble
    appendUserMessage(message);

    // Add assistant bubble with thinking dots
    const assistantDiv = createAssistantBubble();
    const bodyEl = assistantDiv.querySelector('.message-body');
    bodyEl.innerHTML = `
        <div class="thinking">
            <div class="thinking-dot"></div>
            <div class="thinking-dot"></div>
            <div class="thinking-dot"></div>
        </div>
    `;
    scrollToBottom();

    let fullText = '';

    try {
        const resp = await fetch('/api/chat', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ message, conv_id: currentConvId })
        });

        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;

            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop();  // keep incomplete line

            for (const line of lines) {
                if (!line.startsWith('data: ')) continue;
                try {
                    const event = JSON.parse(line.slice(6));
                    handleEvent(event, bodyEl, assistantDiv, fullText);
                    if (event.type === 'token') fullText += event.content;
                    if (event.type === 'done' && event.conv_id) {
                        currentConvId = event.conv_id;
                        loadConversations();
                    }
                } catch {
                    // Skip malformed JSON
                }
            }
        }
    } catch (err) {
        bodyEl.innerHTML = `<div class="status-msg error">Connection error: ${err.message}</div>`;
    }

    isStreaming = false;
    sendBtn.disabled = false;
    inputEl.focus();
}

// ── Event Handling ────────────────────────────────
function handleEvent(event, bodyEl, containerEl, prevText) {
    switch (event.type) {
        case 'token':
            // Remove thinking dots on first token
            const thinking = bodyEl.querySelector('.thinking');
            if (thinking) thinking.remove();

            // We re-render the full markdown each time for correctness
            const currentText = prevText + event.content;
            bodyEl.innerHTML = renderMarkdown(currentText);
            scrollToBottom();
            break;

        case 'status':
            const statusClass = event.content.includes('✅') ? 'success'
                : event.content.includes('❌') || event.content.includes('⛔') ? 'error'
                    : event.content.includes('🔍') ? 'warning'
                        : 'info';
            const statusDiv = document.createElement('div');
            statusDiv.className = `status-msg ${statusClass}`;
            statusDiv.textContent = `⚡ Risk Intelligence: ${event.content}`;
            bodyEl.appendChild(statusDiv);
            scrollToBottom();
            break;

        case 'risk_decision':
            const res = JSON.parse(event.content);
            const rdDiv = document.createElement('div');
            rdDiv.className = 'result-card';
            rdDiv.innerHTML = `
                <div class="result-header">
                    <span class="decision-pill ${res.decision.toLowerCase().includes('approve') ? 'approve' : 'reject'}">${res.decision}</span>
                    <span class="score-pill">Score: ${res.score}</span>
                </div>
                <div class="result-body">
                    <p><strong>Insight:</strong> ${res.explanation}</p>
                    <p><strong>Recommendation:</strong> ${res.recommendation}</p>
                </div>
            `;
            bodyEl.appendChild(rdDiv);
            scrollToBottom();
            break;

        case 'portfolio_insights':
            const pi = JSON.parse(event.content);
            const piDiv = document.createElement('div');
            piDiv.className = 'output-block';
            piDiv.innerHTML = `
                <div class="output-header">📊 Portfolio Audit Results</div>
                <div class="output-content">${renderMarkdown(pi.insights || 'No insights available.')}</div>
            `;
            bodyEl.appendChild(piDiv);
            scrollToBottom();
            break;

        case 'output':
            const outDiv = document.createElement('div');
            outDiv.className = 'output-block';
            outDiv.innerHTML = `
                <div class="output-header">Output</div>
                <div class="output-content">${escapeHtml(event.content)}</div>
            `;
            bodyEl.appendChild(outDiv);
            scrollToBottom();
            break;

        case 'error':
            const errDiv = document.createElement('div');
            errDiv.className = 'status-msg error';
            errDiv.textContent = event.content;
            bodyEl.appendChild(errDiv);
            scrollToBottom();
            break;

        case 'search_results':
            const srDiv = document.createElement('div');
            srDiv.className = 'output-block';
            srDiv.innerHTML = `
                <div class="output-header">Search Results</div>
                <div class="output-content" style="color: var(--text-secondary)">${renderMarkdown(event.content)}</div>
            `;
            bodyEl.appendChild(srDiv);
            scrollToBottom();
            break;

        case 'file_content':
            const fcDiv = document.createElement('div');
            fcDiv.className = 'output-block';
            fcDiv.innerHTML = `
                <div class="output-header">📄 ${escapeHtml(event.path || 'File')}</div>
                <div class="output-content">${escapeHtml(event.content)}</div>
            `;
            bodyEl.appendChild(fcDiv);
            scrollToBottom();
            break;
    }
}

// ── UI Helpers ────────────────────────────────────
function appendUserMessage(text) {
    const div = document.createElement('div');
    div.className = 'message user';
    div.innerHTML = `
        <div class="message-header">
            <div class="message-avatar">👤</div>
            <span class="message-role">You</span>
        </div>
        <div class="message-body">${renderMarkdown(text)}</div>
    `;
    messagesEl.appendChild(div);
    scrollToBottom();
}

function appendAssistantMessage(text) {
    const div = createAssistantBubble();
    div.querySelector('.message-body').innerHTML = renderMarkdown(text);
    scrollToBottom();
}

function createAssistantBubble() {
    const div = document.createElement('div');
    div.className = 'message assistant';
    div.innerHTML = `
        <div class="message-header">
            <div class="message-avatar">💼</div>
            <span class="message-role">Risk Intel Platform</span>
        </div>
        <div class="message-body"></div>
    `;
    messagesEl.appendChild(div);
    return div;
}

// ── Markdown Rendering ────────────────────────────
function renderMarkdown(text) {
    // Clean tool tags from display
    let clean = text.replace(/\[TOOL:\s*\w+\]/g, '');

    let html = marked.parse(clean);

    // Add copy buttons and language labels to code blocks
    html = html.replace(
        /<pre><code class="language-(\w+)">/g,
        '<pre><div class="code-header"><span>$1</span><button class="copy-btn" onclick="copyCode(this)">Copy</button></div><code class="language-$1">'
    );

    // Generic code blocks without language
    html = html.replace(
        /<pre><code>(?!<)/g,
        '<pre><div class="code-header"><span>code</span><button class="copy-btn" onclick="copyCode(this)">Copy</button></div><code>'
    );

    return html;
}

function copyCode(btn) {
    const codeEl = btn.closest('pre').querySelector('code');
    navigator.clipboard.writeText(codeEl.textContent).then(() => {
        btn.textContent = 'Copied!';
        setTimeout(() => btn.textContent = 'Copy', 2000);
    });
}

// ── Enhance Modal ─────────────────────────────────
function showEnhanceModal() {
    const overlay = document.createElement('div');
    overlay.className = 'modal-overlay';
    overlay.innerHTML = `
        <div class="modal">
            <h3>🧠 Self-Enhance</h3>
            <p>Enter a topic and the agent will search the web, learn about it, and store the knowledge for future use.</p>
            <input type="text" id="enhanceInput" placeholder="e.g., Python async best practices" autofocus>
            <div class="modal-actions">
                <button class="btn btn-secondary" onclick="this.closest('.modal-overlay').remove()">Cancel</button>
                <button class="btn btn-primary" onclick="runEnhance()">Learn</button>
            </div>
        </div>
    `;
    document.body.appendChild(overlay);
    overlay.querySelector('input').focus();

    // Close on backdrop click
    overlay.addEventListener('click', (e) => {
        if (e.target === overlay) overlay.remove();
    });

    // Enter to submit
    overlay.querySelector('input').addEventListener('keydown', (e) => {
        if (e.key === 'Enter') runEnhance();
    });
}

async function runEnhance() {
    const input = $('#enhanceInput');
    const topic = input?.value?.trim();
    if (!topic) return;

    const overlay = input.closest('.modal-overlay');
    overlay.remove();

    // Show in chat
    const w = $('#welcome');
    if (w) w.style.display = 'none';

    appendUserMessage(`🧠 Learn about: ${topic}`);
    const assistantDiv = createAssistantBubble();
    const bodyEl = assistantDiv.querySelector('.message-body');
    bodyEl.innerHTML = '<div class="status-msg info">🧠 Searching and learning...</div>';

    try {
        const resp = await fetch('/api/enhance', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({ topic })
        });

        const reader = resp.body.getReader();
        const decoder = new TextDecoder();
        let buffer = '';

        while (true) {
            const { value, done } = await reader.read();
            if (done) break;
            buffer += decoder.decode(value, { stream: true });
            const lines = buffer.split('\n');
            buffer = lines.pop();

            for (const line of lines) {
                if (!line.startsWith('data: ')) continue;
                try {
                    const event = JSON.parse(line.slice(6));
                    if (event.type === 'knowledge') {
                        bodyEl.innerHTML = `
                            <div class="status-msg success">✅ Knowledge stored!</div>
                            <div class="output-block">
                                <div class="output-header">Learned Content</div>
                                <div class="output-content" style="color: var(--text-secondary)">${escapeHtml(event.content?.substring(0, 2000) || '')}</div>
                            </div>
                        `;
                    }
                } catch { }
            }
        }
    } catch (err) {
        bodyEl.innerHTML = `<div class="status-msg error">Failed: ${err.message}</div>`;
    }
    scrollToBottom();
}

// ── Utilities ─────────────────────────────────────
function scrollToBottom() {
    messagesContainer.scrollTop = messagesContainer.scrollHeight;
}

function autoResize() {
    inputEl.style.height = 'auto';
    inputEl.style.height = Math.min(inputEl.scrollHeight, 200) + 'px';
}

function toggleSidebar() {
    sidebar.classList.toggle('hidden');
}

function escapeHtml(str) {
    if (!str) return '';
    const div = document.createElement('div');
    div.textContent = str;
    return div.innerHTML;
}
