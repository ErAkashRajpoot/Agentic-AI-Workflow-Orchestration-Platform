import React, { useState, useEffect } from "react";
import { getStatus } from "../api";

const AGENTS = [
  { id: "researcher", label: "🔍 Researcher", color: "#3b82f6", desc: "Web search + analysis" },
  { id: "summarizer", label: "📝 Summarizer", color: "#10b981", desc: "Concise summaries" },
  { id: "code_writer", label: "💻 Code Writer", color: "#8b5cf6", desc: "Write + execute code" },
  { id: "analysis", label: "📊 Analysis", color: "#f59e0b", desc: "Deep reasoning + math" },
  { id: "custom", label: "⚙️ Custom", color: "#6b7280", desc: "Custom instructions" },
];

export default function Sidebar({ mode, onModeChange, onAgenticRun, loading }) {
  const [agenticPrompt, setAgenticPrompt] = useState("");
  const [serverStatus, setServerStatus] = useState(null);

  // Fetch server status on mount
  useEffect(() => {
    getStatus().then(setServerStatus).catch(() => setServerStatus(null));
    const interval = setInterval(() => {
      getStatus().then(setServerStatus).catch(() => setServerStatus(null));
    }, 30000); // refresh every 30s
    return () => clearInterval(interval);
  }, []);

  const onDragStart = (event, agentId) => {
    event.dataTransfer.setData("application/reactflow", agentId);
    event.dataTransfer.effectAllowed = "move";
  };

  const handleAgenticSubmit = () => {
    if (agenticPrompt.trim()) {
      onAgenticRun(agenticPrompt.trim());
    }
  };

  const handleKeyDown = (e) => {
    if (e.key === "Enter" && (e.ctrlKey || e.metaKey)) {
      handleAgenticSubmit();
    }
  };

  return (
    <div style={styles.sidebar}>
      {/* Brand */}
      <div style={styles.brand}>
        <div style={styles.brandIcon}>🧠</div>
        <div>
          <div style={styles.brandName}>Agentic AI</div>
          <div style={styles.brandSub}>LangGraph Orchestrator</div>
        </div>
      </div>

      {/* Mode Toggle */}
      <div style={styles.modeToggle}>
        <button
          style={{ ...styles.modeBtn, ...(mode === "manual" ? styles.modeBtnActive : {}) }}
          onClick={() => onModeChange("manual")}
        >
          ⚡ Manual
        </button>
        <button
          style={{ ...styles.modeBtn, ...(mode === "agentic" ? styles.modeBtnActive : {}) }}
          onClick={() => onModeChange("agentic")}
        >
          🧠 Auto-Plan
        </button>
      </div>

      {/* Manual Mode */}
      {mode === "manual" && (
        <>
          <p style={styles.hint}>Drag agents to the canvas →</p>
          {AGENTS.map((agent) => (
            <div
              key={agent.id}
              className="agent-item"
              draggable
              onDragStart={(event) => onDragStart(event, agent.id)}
              style={{ ...styles.agentCard, borderLeft: `4px solid ${agent.color}` }}
            >
              <div style={styles.agentLabel}>{agent.label}</div>
              <div style={styles.agentDesc}>{agent.desc}</div>
            </div>
          ))}
        </>
      )}

      {/* Agentic Mode */}
      {mode === "agentic" && (
        <div style={styles.agenticSection}>
          <p style={styles.hint}>
            Describe your goal. The planner will decompose it and assign agents automatically.
          </p>
          <textarea
            value={agenticPrompt}
            onChange={(e) => setAgenticPrompt(e.target.value)}
            onKeyDown={handleKeyDown}
            placeholder="e.g., Research the latest AI trends, analyze the top 3 frameworks, and write a comparison report..."
            style={styles.textarea}
            rows={6}
          />
          <button
            onClick={handleAgenticSubmit}
            disabled={loading || !agenticPrompt.trim()}
            style={{
              ...styles.runBtn,
              opacity: loading || !agenticPrompt.trim() ? 0.5 : 1,
              cursor: loading ? "wait" : "pointer",
            }}
          >
            {loading ? (
              <span>
                <span style={styles.spinner}>⏳</span> Planning & Executing...
              </span>
            ) : (
              "🚀 Run Agentic Flow"
            )}
          </button>
          <div style={styles.shortcutHint}>Ctrl+Enter to run</div>
        </div>
      )}

      {/* Status Panel */}
      <div style={styles.statusPanel}>
        {/* LLM Provider */}
        {serverStatus?.llm && (
          <div style={styles.statusItem}>
            <div style={styles.statusDot(serverStatus.llm.has_key !== false)} />
            <div style={styles.statusText}>
              <span style={styles.statusLabel}>LLM</span>
              <span style={styles.statusValue}>
                {serverStatus.llm.provider} — {serverStatus.llm.model?.split("-").slice(0, 2).join("-")}
              </span>
            </div>
          </div>
        )}

        {/* Memory */}
        {serverStatus?.memory && (
          <div style={styles.statusItem}>
            <div style={styles.statusDot(true, "#8b5cf6")} />
            <div style={styles.statusText}>
              <span style={styles.statusLabel}>Memory</span>
              <span style={styles.statusValue}>
                {serverStatus.memory.long_term_docs} docs stored
              </span>
            </div>
          </div>
        )}

        {/* Tools */}
        {serverStatus?.tools && (
          <div style={styles.statusItem}>
            <div style={styles.statusDot(true, "#f59e0b")} />
            <div style={styles.statusText}>
              <span style={styles.statusLabel}>Tools</span>
              <span style={styles.statusValue}>
                {serverStatus.tools.length} active
              </span>
            </div>
          </div>
        )}
      </div>

      {/* Footer */}
      <div style={styles.footer}>
        <span style={styles.footerText}>v3.0 • Powered by LangGraph + Groq</span>
      </div>
    </div>
  );
}

const styles = {
  sidebar: {
    width: "290px",
    minWidth: "290px",
    background: "linear-gradient(180deg, #12121a 0%, #161621 100%)",
    borderRight: "1px solid #2a2a3d",
    display: "flex",
    flexDirection: "column",
    padding: "16px",
    gap: "8px",
    overflowY: "auto",
  },
  brand: {
    display: "flex",
    alignItems: "center",
    gap: "12px",
    marginBottom: "16px",
    paddingBottom: "16px",
    borderBottom: "1px solid #2a2a3d",
  },
  brandIcon: {
    fontSize: "32px",
    lineHeight: 1,
  },
  brandName: {
    color: "#f1f5f9",
    fontSize: "18px",
    fontWeight: 700,
    letterSpacing: "-0.5px",
  },
  brandSub: {
    color: "#64748b",
    fontSize: "11px",
    fontWeight: 500,
  },
  modeToggle: {
    display: "flex",
    gap: "4px",
    background: "#1e1e2e",
    borderRadius: "10px",
    padding: "4px",
    marginBottom: "8px",
  },
  modeBtn: {
    flex: 1,
    padding: "9px 12px",
    border: "none",
    borderRadius: "8px",
    background: "transparent",
    color: "#94a3b8",
    fontSize: "13px",
    fontWeight: 600,
    cursor: "pointer",
    transition: "all 0.2s",
  },
  modeBtnActive: {
    background: "linear-gradient(135deg, #3b82f6, #6366f1)",
    color: "#fff",
    boxShadow: "0 2px 8px rgba(59, 130, 246, 0.3)",
  },
  hint: {
    color: "#64748b",
    fontSize: "12px",
    margin: "4px 0 12px 0",
    lineHeight: "1.4",
  },
  agentCard: {
    padding: "12px 14px",
    marginBottom: "6px",
    borderRadius: "10px",
    background: "#1e1e2e",
    cursor: "grab",
    transition: "transform 0.15s, box-shadow 0.15s",
    userSelect: "none",
  },
  agentLabel: {
    color: "#e2e8f0",
    fontSize: "14px",
    fontWeight: 600,
  },
  agentDesc: {
    color: "#64748b",
    fontSize: "11px",
    marginTop: "2px",
  },
  agenticSection: {
    display: "flex",
    flexDirection: "column",
    gap: "10px",
  },
  textarea: {
    width: "100%",
    padding: "12px",
    borderRadius: "10px",
    border: "1px solid #2a2a3d",
    background: "#1e1e2e",
    color: "#e2e8f0",
    fontSize: "13px",
    fontFamily: "inherit",
    resize: "vertical",
    outline: "none",
    lineHeight: "1.5",
    boxSizing: "border-box",
    transition: "border-color 0.2s",
  },
  runBtn: {
    padding: "12px 16px",
    borderRadius: "10px",
    border: "none",
    background: "linear-gradient(135deg, #3b82f6, #8b5cf6)",
    color: "#fff",
    fontSize: "14px",
    fontWeight: 600,
    transition: "opacity 0.2s, transform 0.1s",
  },
  shortcutHint: {
    color: "#475569",
    fontSize: "11px",
    textAlign: "center",
  },
  spinner: {
    display: "inline-block",
    animation: "spin 1s linear infinite",
  },
  statusPanel: {
    marginTop: "auto",
    display: "flex",
    flexDirection: "column",
    gap: "8px",
    padding: "12px",
    background: "#1a1a28",
    borderRadius: "10px",
    border: "1px solid #2a2a3d",
  },
  statusItem: {
    display: "flex",
    alignItems: "center",
    gap: "8px",
  },
  statusDot: (active = true, color = "#10b981") => ({
    width: "8px",
    height: "8px",
    borderRadius: "50%",
    background: active ? color : "#475569",
    boxShadow: active ? `0 0 6px ${color}60` : "none",
    flexShrink: 0,
  }),
  statusText: {
    display: "flex",
    justifyContent: "space-between",
    flex: 1,
    alignItems: "center",
  },
  statusLabel: {
    color: "#94a3b8",
    fontSize: "11px",
    fontWeight: 600,
    textTransform: "uppercase",
    letterSpacing: "0.5px",
  },
  statusValue: {
    color: "#cbd5e1",
    fontSize: "11px",
  },
  footer: {
    paddingTop: "12px",
    borderTop: "1px solid #2a2a3d",
    marginTop: "8px",
  },
  footerText: {
    color: "#475569",
    fontSize: "10px",
  },
};
