from flask import Flask, jsonify, render_template_string, request
from google import genai

from app import API_KEY, MODEL_NAME, ask_gemini
from memory import ConversationMemory

app = Flask(__name__)
client = genai.Client(api_key=API_KEY)
memory = ConversationMemory(max_turns=12)

HTML_PAGE = """
<!DOCTYPE html>
<html lang="en">
<head>
  <meta charset="UTF-8" />
  <meta name="viewport" content="width=device-width, initial-scale=1.0" />
  <title>Gemini • AI Chat</title>
  <style>
    :root {
      --bg-canvas: #131314;
      --bg-sidebar: #1e1f20;
      --bg-hover: #282a2c;
      --bg-pill: #1e1f20;
      --bg-user-chip: #282a2c;
      --text-primary: #e3e3e3;
      --text-secondary: #9aa0a6;
      --border-subtle: rgba(227, 227, 227, 0.12);
      --accent-blue: #a8c7fa;
      --accent-sparkle: #7cacf8;
    }

    * {
      box-sizing: border-box;
      margin: 0;
      padding: 0;
      font-family: "Google Sans", "Inter", "Segoe UI", system-ui, sans-serif;
    }

    body {
      background: var(--bg-canvas);
      color: var(--text-primary);
      height: 100vh;
      overflow: hidden;
      display: flex;
    }

    .sidebar {
      width: 270px;
      background: var(--bg-sidebar);
      display: flex;
      flex-direction: column;
      justify-content: space-between;
      padding: 14px 12px;
      transition: width 0.2s ease, padding 0.2s ease;
      border-right: 1px solid var(--border-subtle);
      flex-shrink: 0;
    }

    .sidebar.collapsed {
      width: 64px;
      padding: 14px 10px;
    }

    .sidebar-top {
      display: flex;
      flex-direction: column;
      gap: 14px;
      overflow: hidden;
      flex: 1;
    }

    .top-row {
      display: flex;
      align-items: center;
      justify-content: space-between;
      padding: 0 4px;
    }

    .menu-btn {
      width: 38px;
      height: 38px;
      border-radius: 50%;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-size: 18px;
      cursor: pointer;
      display: grid;
      place-items: center;
    }

    .menu-btn:hover {
      background: var(--bg-hover);
    }

    .model-chip {
      font-size: 11.5px;
      color: var(--accent-blue);
      background: rgba(168, 199, 250, 0.1);
      border: 1px solid rgba(168, 199, 250, 0.22);
      padding: 4px 10px;
      border-radius: 999px;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      max-width: 165px;
    }

    .sidebar.collapsed .model-chip,
    .sidebar.collapsed .label-text,
    .sidebar.collapsed .recent-section {
      display: none;
    }

    .new-chat-btn {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 10px 14px;
      border-radius: 999px;
      border: none;
      background: #282a2c;
      color: var(--text-primary);
      font-size: 13.5px;
      font-weight: 500;
      cursor: pointer;
      width: 100%;
      white-space: nowrap;
    }

    .new-chat-btn:hover {
      background: #333538;
    }

    .sidebar.collapsed .new-chat-btn {
      justify-content: center;
      padding: 10px;
    }

    .recent-section {
      display: flex;
      flex-direction: column;
      gap: 4px;
      overflow-y: auto;
      margin-top: 4px;
      flex: 1;
    }

    .recent-title {
      font-size: 12px;
      font-weight: 600;
      color: var(--text-secondary);
      padding: 6px 12px;
    }

    .recent-item {
      display: flex;
      align-items: center;
      gap: 8px;
      padding: 9px 12px;
      border-radius: 999px;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-size: 13px;
      text-align: left;
      cursor: pointer;
      white-space: nowrap;
      overflow: hidden;
      text-overflow: ellipsis;
      width: 100%;
    }

    .recent-item:hover {
      background: var(--bg-hover);
    }

    .recent-item.active {
      background: #333538;
      font-weight: 500;
    }

    .empty-recent {
      font-size: 12px;
      color: var(--text-secondary);
      padding: 6px 12px;
    }

    .sidebar-bottom {
      padding-top: 8px;
      border-top: 1px solid var(--border-subtle);
    }

    .side-action-btn {
      display: flex;
      align-items: center;
      gap: 12px;
      padding: 9px 12px;
      border-radius: 999px;
      border: none;
      background: transparent;
      color: var(--text-secondary);
      font-size: 13px;
      cursor: pointer;
      white-space: nowrap;
      width: 100%;
      text-align: left;
    }

    .side-action-btn:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }

    .sidebar.collapsed .side-action-btn {
      justify-content: center;
      padding: 9px;
    }

    .main-stage {
      flex: 1;
      display: flex;
      flex-direction: column;
      height: 100vh;
      position: relative;
      background: var(--bg-canvas);
    }

    .top-header {
      height: 58px;
      padding: 0 24px;
      display: flex;
      align-items: center;
      justify-content: space-between;
    }

    .brand-title {
      font-size: 20px;
      font-weight: 500;
      color: #e8eaed;
    }

    .status-dot {
      display: inline-flex;
      align-items: center;
      gap: 7px;
      font-size: 12px;
      color: var(--text-secondary);
    }

    .status-dot::before {
      content: "";
      width: 8px;
      height: 8px;
      border-radius: 50%;
      background: #8ab4f8;
    }

    .chat-container {
      flex: 1;
      overflow-y: auto;
      padding: 12px 20px 140px;
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .chat-inner {
      width: 100%;
      max-width: 780px;
      display: flex;
      flex-direction: column;
      gap: 22px;
    }

    .welcome-block {
      padding: 28px 0 12px;
    }

    .welcome-greeting {
      font-size: 36px;
      font-weight: 500;
      line-height: 1.2;
      background: linear-gradient(90deg, #4285f4, #9b72cb, #d96570);
      -webkit-background-clip: text;
      -webkit-text-fill-color: transparent;
      margin-bottom: 8px;
    }

    .welcome-sub {
      font-size: 16px;
      color: var(--text-secondary);
      margin-bottom: 22px;
    }

    .suggestion-grid {
      display: grid;
      grid-template-columns: repeat(2, minmax(0, 1fr));
      gap: 12px;
    }

    .suggestion-card {
      background: var(--bg-sidebar);
      border: 1px solid var(--border-subtle);
      border-radius: 16px;
      padding: 14px 16px;
      text-align: left;
      color: var(--text-primary);
      font-size: 13.5px;
      line-height: 1.45;
      cursor: pointer;
    }

    .suggestion-card:hover {
      background: var(--bg-hover);
      border-color: rgba(168, 199, 250, 0.35);
    }

    .user-row {
      display: flex;
      justify-content: flex-end;
    }

    .user-bubble {
      max-width: 76%;
      background: var(--bg-user-chip);
      color: var(--text-primary);
      padding: 12px 18px;
      border-radius: 20px 20px 6px 20px;
      font-size: 14.5px;
      line-height: 1.55;
      white-space: pre-wrap;
      word-break: break-word;
    }

    .model-row {
      display: flex;
      align-items: flex-start;
      gap: 14px;
      width: 100%;
    }

    .sparkle-badge {
      width: 32px;
      height: 32px;
      border-radius: 50%;
      background: rgba(124, 172, 248, 0.12);
      color: var(--accent-sparkle);
      display: grid;
      place-items: center;
      font-size: 16px;
      flex-shrink: 0;
      margin-top: 2px;
    }

    .model-content-wrap {
      flex: 1;
      min-width: 0;
    }

    .model-body {
      font-size: 14.5px;
      line-height: 1.68;
      color: var(--text-primary);
      white-space: pre-wrap;
      word-break: break-word;
    }

    .model-body code {
      background: #282a2c;
      color: #a8c7fa;
      padding: 2px 6px;
      border-radius: 6px;
      font-family: Consolas, "Courier New", monospace;
      font-size: 13px;
    }

    .model-body pre {
      background: #1e1f20;
      border: 1px solid var(--border-subtle);
      border-radius: 12px;
      padding: 14px;
      overflow-x: auto;
      margin: 10px 0;
      white-space: pre;
    }

    .msg-toolbar {
      display: flex;
      align-items: center;
      gap: 6px;
      margin-top: 8px;
    }

    .tool-btn {
      background: transparent;
      border: none;
      color: var(--text-secondary);
      font-size: 12.5px;
      padding: 5px 9px;
      border-radius: 999px;
      cursor: pointer;
    }

    .tool-btn:hover {
      background: var(--bg-hover);
      color: var(--text-primary);
    }

    .composer-dock {
      position: absolute;
      bottom: 0;
      left: 0;
      right: 0;
      padding: 12px 20px 18px;
      background: linear-gradient(to top, var(--bg-canvas) 75%, transparent);
      display: flex;
      flex-direction: column;
      align-items: center;
    }

    .input-box {
      width: 100%;
      max-width: 780px;
      background: var(--bg-pill);
      border: 1px solid rgba(227, 227, 227, 0.14);
      border-radius: 28px;
      padding: 10px 14px 10px 20px;
      display: flex;
      align-items: flex-end;
      gap: 10px;
    }

    .input-box:focus-within {
      background: #252729;
      border-color: rgba(168, 199, 250, 0.45);
    }

    .input-box textarea {
      flex: 1;
      border: none;
      background: transparent;
      color: var(--text-primary);
      font-size: 14.5px;
      line-height: 1.5;
      resize: none;
      max-height: 150px;
      overflow-y: auto;
      outline: none;
      padding: 4px 0;
    }

    .input-box textarea::placeholder {
      color: var(--text-secondary);
    }

    .send-btn {
      width: 38px;
      height: 38px;
      border-radius: 50%;
      border: none;
      background: var(--accent-blue);
      color: #0b192c;
      font-size: 16px;
      font-weight: 700;
      cursor: pointer;
      display: grid;
      place-items: center;
      flex-shrink: 0;
    }

    .send-btn:disabled {
      opacity: 0.45;
      cursor: not-allowed;
    }

    .disclaimer {
      margin-top: 8px;
      font-size: 11.5px;
      color: var(--text-secondary);
      text-align: center;
    }

    @media (max-width: 768px) {
      .suggestion-grid {
        grid-template-columns: 1fr;
      }
    }
  </style>
</head>
<body>
  <aside class="sidebar" id="sidebar">
    <div class="sidebar-top">
      <div class="top-row">
        <button class="menu-btn" id="menuToggleBtn" type="button" title="Toggle menu">☰</button>
        <span class="model-chip">{{ model_name }}</span>
      </div>

      <button class="new-chat-btn" id="newChatBtn" type="button">
        <span>＋</span>
        <span class="label-text">New chat</span>
      </button>

      <div class="recent-section" id="recentSection">
        <div class="recent-title">Recent</div>
        <div id="recentList"></div>
      </div>
    </div>

    <div class="sidebar-bottom">
      <button class="side-action-btn" id="clearAllBtn" type="button">
        <span>🗑</span>
        <span class="label-text">Clear all history</span>
      </button>
    </div>
  </aside>

  <main class="main-stage">
    <header class="top-header">
      <div class="brand-title">Gemini</div>
      <div class="status-dot" id="statusLabel">Context memory active</div>
    </header>

    <div class="chat-container" id="chatContainer">
      <div class="chat-inner" id="chatInner"></div>
    </div>

    <div class="composer-dock">
      <div class="input-box">
        <textarea
          id="promptInput"
          rows="1"
          placeholder="Ask Gemini"
        ></textarea>
        <button type="button" class="send-btn" id="sendBtn" title="Send message">➤</button>
      </div>
      <div class="disclaimer">Powered by Gemini API • Press Enter to send, Shift+Enter for new line</div>
    </div>
  </main>

  <script>
    window.addEventListener("DOMContentLoaded", function () {
      const STORAGE_KEY = "gemini_flask_sessions_v2";

      const sidebar = document.getElementById("sidebar");
      const menuToggleBtn = document.getElementById("menuToggleBtn");
      const newChatBtn = document.getElementById("newChatBtn");
      const clearAllBtn = document.getElementById("clearAllBtn");
      const chatInner = document.getElementById("chatInner");
      const chatContainer = document.getElementById("chatContainer");
      const promptInput = document.getElementById("promptInput");
      const sendBtn = document.getElementById("sendBtn");
      const recentList = document.getElementById("recentList");
      const statusLabel = document.getElementById("statusLabel");

      let isGenerating = false;
      let state = loadState();

      function createSession() {
        return {
          id: "s_" + Date.now() + "_" + Math.random().toString(36).slice(2, 6),
          title: "New chat",
          messages: []
        };
      }

      function loadState() {
        try {
          const raw = window.localStorage.getItem(STORAGE_KEY);
          if (raw) {
            const parsed = JSON.parse(raw);
            if (parsed && Array.isArray(parsed.sessions) && parsed.sessions.length > 0) {
              const found = parsed.sessions.some(function (s) { return s.id === parsed.activeId; });
              return {
                sessions: parsed.sessions,
                activeId: found ? parsed.activeId : parsed.sessions[0].id
              };
            }
          }
        } catch (e) {}
        const first = createSession();
        return { sessions: [first], activeId: first.id };
      }

      function saveState() {
        try {
          window.localStorage.setItem(STORAGE_KEY, JSON.stringify(state));
        } catch (e) {}
      }

      function getActiveSession() {
        let current = state.sessions.find(function (s) { return s.id === state.activeId; });
        if (!current) {
          current = createSession();
          state.sessions.unshift(current);
          state.activeId = current.id;
        }
        return current;
      }

      function escapeHtml(str) {
        return String(str || "")
          .replace(/&/g, "&amp;")
          .replace(/</g, "&lt;")
          .replace(/>/g, "&gt;");
      }

      function formatRichText(text) {
        const raw = String(text || "");
        const parts = raw.split("```");
        let html = "";
        for (let i = 0; i < parts.length; i++) {
          if (i % 2 === 1) {
            html += "<pre><code>" + escapeHtml(parts[i].replace(/^\\w+\\n/, "")) + "</code></pre>";
          } else {
            let safe = escapeHtml(parts[i]);
            safe = safe.replace(/`([^`]+)`/g, "<code>$1</code>");
            safe = safe.replace(/\\*\\*([^*]+)\\*\\*/g, "<strong>$1</strong>");
            html += safe;
          }
        }
        return html;
      }

      function renderRecentSidebar() {
        recentList.innerHTML = "";
        const items = state.sessions.filter(function (s) {
          return (s.messages && s.messages.length > 0) || s.id === state.activeId;
        });

        if (items.length === 0) {
          const empty = document.createElement("div");
          empty.className = "empty-recent";
          empty.textContent = "No chats yet";
          recentList.appendChild(empty);
          return;
        }

        items.forEach(function (sess) {
          const btn = document.createElement("button");
          btn.type = "button";
          btn.className = "recent-item" + (sess.id === state.activeId ? " active" : "");
          const title = sess.title || "New chat";
          btn.textContent = "💬 " + (title.length > 26 ? title.slice(0, 26) + "…" : title);
          btn.title = title;
          btn.addEventListener("click", function () {
            switchSession(sess.id);
          });
          recentList.appendChild(btn);
        });
      }

      function renderWelcome() {
        const welcome = document.createElement("div");
        welcome.className = "welcome-block";

        const greeting = document.createElement("div");
        greeting.className = "welcome-greeting";
        greeting.textContent = "Hello!";

        const sub = document.createElement("div");
        sub.className = "welcome-sub";
        sub.textContent = "How can I help you today?";

        const grid = document.createElement("div");
        grid.className = "suggestion-grid";

        const prompts = [
          "Explain Python decorators with a short practical example",
          "Give me 4 project ideas using Python and AI APIs",
          "How does conversation memory work in an LLM chatbot?",
          "Help me write clean, readable code and debug errors"
        ];

        prompts.forEach(function (p) {
          const card = document.createElement("button");
          card.type = "button";
          card.className = "suggestion-card";
          card.textContent = p;
          card.addEventListener("click", function () {
            sendMessage(p);
          });
          grid.appendChild(card);
        });

        welcome.appendChild(greeting);
        welcome.appendChild(sub);
        welcome.appendChild(grid);
        chatInner.appendChild(welcome);
      }

      function appendUserBubble(text) {
        const row = document.createElement("div");
        row.className = "user-row";

        const bubble = document.createElement("div");
        bubble.className = "user-bubble";
        bubble.textContent = text;

        row.appendChild(bubble);
        chatInner.appendChild(row);
      }

      function appendAssistantBubble(text, msgIndex, pending) {
        const row = document.createElement("div");
        row.className = "model-row";

        const badge = document.createElement("div");
        badge.className = "sparkle-badge";
        badge.textContent = "✦";

        const wrap = document.createElement("div");
        wrap.className = "model-content-wrap";

        const body = document.createElement("div");
        body.className = "model-body";
        body.innerHTML = pending ? "Thinking…" : formatRichText(text);

        const toolbar = document.createElement("div");
        toolbar.className = "msg-toolbar";

        const copyBtn = document.createElement("button");
        copyBtn.type = "button";
        copyBtn.className = "tool-btn";
        copyBtn.textContent = "Copy";
        copyBtn.addEventListener("click", function () {
          const txt = body.innerText || "";
          if (navigator.clipboard && navigator.clipboard.writeText) {
            navigator.clipboard.writeText(txt).catch(function () {});
          }
          copyBtn.textContent = "Copied";
          setTimeout(function () { copyBtn.textContent = "Copy"; }, 1200);
        });

        const regenBtn = document.createElement("button");
        regenBtn.type = "button";
        regenBtn.className = "tool-btn";
        regenBtn.textContent = "Regenerate";
        regenBtn.addEventListener("click", function () {
          regenerateAt(msgIndex);
        });

        toolbar.appendChild(copyBtn);
        toolbar.appendChild(regenBtn);

        wrap.appendChild(body);
        wrap.appendChild(toolbar);

        row.appendChild(badge);
        row.appendChild(wrap);
        chatInner.appendChild(row);

        return body;
      }

      function renderConversation() {
        chatInner.innerHTML = "";
        const sess = getActiveSession();

        if (!sess.messages || sess.messages.length === 0) {
          renderWelcome();
        } else {
          sess.messages.forEach(function (msg, idx) {
            if (msg.role === "user") {
              appendUserBubble(msg.text);
            } else {
              appendAssistantBubble(msg.text, idx, false);
            }
          });
        }

        renderRecentSidebar();
        chatContainer.scrollTop = chatContainer.scrollHeight;
      }

      async function syncBackendHistory(messages) {
        try {
          await fetch("/sync_history", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ messages: messages || [] })
          });
        } catch (e) {}
      }

      async function switchSession(sessionId) {
        if (isGenerating) return;
        state.activeId = sessionId;
        saveState();
        const sess = getActiveSession();
        await syncBackendHistory(sess.messages);
        renderConversation();
      }

      async function startNewChat() {
        if (isGenerating) return;
        state.sessions = state.sessions.filter(function (s) {
          return s.messages && s.messages.length > 0;
        });
        const fresh = createSession();
        state.sessions.unshift(fresh);
        state.activeId = fresh.id;
        saveState();

        try {
          await fetch("/clear", { method: "POST" });
        } catch (e) {}

        renderConversation();
        promptInput.focus();
      }

      async function clearAllHistory() {
        if (isGenerating) return;
        const fresh = createSession();
        state.sessions = [fresh];
        state.activeId = fresh.id;
        saveState();

        try {
          await fetch("/clear", { method: "POST" });
        } catch (e) {}

        renderConversation();
      }

      function setBusy(busy) {
        isGenerating = busy;
        promptInput.disabled = busy;
        sendBtn.disabled = busy;
        statusLabel.textContent = busy ? "Thinking…" : "Context memory active";
      }

      async function sendMessage(rawText) {
        const cleanText = String(rawText || "").trim();
        if (!cleanText || isGenerating) return;

        const sess = getActiveSession();
        if (sess.messages.length === 0) {
          sess.title = cleanText;
        }

        sess.messages.push({ role: "user", text: cleanText });
        saveState();
        renderConversation();

        const assistantBody = appendAssistantBubble("", sess.messages.length, true);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        setBusy(true);

        try {
          const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: cleanText })
          });
          const data = await response.json();
          const replyText = (data && data.reply) ? data.reply : "No response received.";
          sess.messages.push({ role: "assistant", text: replyText });
          saveState();
          assistantBody.innerHTML = formatRichText(replyText);
        } catch (err) {
          const errText = "Request failed: " + (err && err.message ? err.message : "Network error");
          sess.messages.push({ role: "assistant", text: errText });
          saveState();
          assistantBody.textContent = errText;
        } finally {
          setBusy(false);
          renderRecentSidebar();
          promptInput.focus();
          chatContainer.scrollTop = chatContainer.scrollHeight;
        }
      }

      async function regenerateAt(assistantIndex) {
        if (isGenerating) return;
        const sess = getActiveSession();

        let prevUserText = "";
        for (let i = assistantIndex - 1; i >= 0; i--) {
          if (sess.messages[i] && sess.messages[i].role === "user") {
            prevUserText = sess.messages[i].text;
            break;
          }
        }
        if (!prevUserText) return;

        sess.messages = sess.messages.slice(0, assistantIndex);
        saveState();
        await syncBackendHistory(sess.messages);
        renderConversation();

        const assistantBody = appendAssistantBubble("", sess.messages.length, true);
        chatContainer.scrollTop = chatContainer.scrollHeight;
        setBusy(true);

        try {
          const response = await fetch("/chat", {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ message: prevUserText })
          });
          const data = await response.json();
          const replyText = (data && data.reply) ? data.reply : "No response received.";
          sess.messages.push({ role: "assistant", text: replyText });
          saveState();
          assistantBody.innerHTML = formatRichText(replyText);
        } catch (err) {
          const errText = "Request failed: " + (err && err.message ? err.message : "Network error");
          sess.messages.push({ role: "assistant", text: errText });
          saveState();
          assistantBody.textContent = errText;
        } finally {
          setBusy(false);
          chatContainer.scrollTop = chatContainer.scrollHeight;
        }
      }

      function submitCurrentInput() {
        const val = promptInput.value.trim();
        if (!val) return;
        promptInput.value = "";
        promptInput.style.height = "auto";
        sendMessage(val);
      }

      menuToggleBtn.addEventListener("click", function () {
        sidebar.classList.toggle("collapsed");
      });

      newChatBtn.addEventListener("click", startNewChat);
      clearAllBtn.addEventListener("click", clearAllHistory);

      sendBtn.addEventListener("click", function (e) {
        e.preventDefault();
        submitCurrentInput();
      });

      promptInput.addEventListener("input", function () {
        promptInput.style.height = "auto";
        promptInput.style.height = Math.min(promptInput.scrollHeight, 150) + "px";
      });

      promptInput.addEventListener("keydown", function (e) {
        if (e.key === "Enter" && !e.shiftKey) {
          e.preventDefault();
          submitCurrentInput();
        }
      });

      renderConversation();
    });
  </script>
</body>
</html>
"""


@app.route("/")
def index():
    return render_template_string(HTML_PAGE, model_name=MODEL_NAME)


@app.route("/chat", methods=["POST"])
def chat():
    user_msg = (request.json or {}).get("message", "")
    reply = ask_gemini(client, user_msg, memory)
    return jsonify({"reply": reply})


@app.route("/clear", methods=["POST"])
def clear():
    memory.clear()
    return jsonify({"status": "ok"})


@app.route("/sync_history", methods=["POST"])
def sync_history():
    payload = request.json or {}
    messages = payload.get("messages", [])
    memory.clear()
    for item in messages:
        role = item.get("role")
        text = item.get("text", "")
        if role in ("user", "assistant") and text:
            memory.add_message(role, text)
    return jsonify({"status": "ok", "count": len(messages)})


if __name__ == "__main__":
    app.run(debug=False, port=5000)