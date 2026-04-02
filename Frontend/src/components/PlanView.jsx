import React, { useState } from "react";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";
import "./PlanView.css";

const STATUS_CONFIG = {
  pending: { icon: "⏳", color: "#64748b", bg: "#1e293b", label: "Pending" },
  running: { icon: "🔄", color: "#3b82f6", bg: "#1e3a5f", label: "Running" },
  done: { icon: "✅", color: "#10b981", bg: "#064e3b", label: "Done" },
  failed: { icon: "❌", color: "#ef4444", bg: "#450a0a", label: "Failed" },
};

const AGENT_CONFIG = {
  researcher: { icon: "🔍", color: "#3b82f6", tools: ["web_search"] },
  analysis: { icon: "📊", color: "#f59e0b", tools: ["calculator", "web_search"] },
  code_writer: { icon: "💻", color: "#8b5cf6", tools: ["code_executor"] },
  summarizer: { icon: "📝", color: "#10b981", tools: [] },
};

export default function PlanView({ result, loading, error, onRun }) {
  const [expandedTask, setExpandedTask] = useState(null);
  const [showTrace, setShowTrace] = useState(false);

  if (!result && !loading && !error) {
    return (
      <div className="plan-empty">
        <div className="plan-empty-icon">🧠</div>
        <h2>Auto-Plan Mode</h2>
        <p>
          Enter your goal in the sidebar and click <strong>"Run Agentic Flow"</strong>.
          <br />
          The AI planner will decompose your goal into tasks and execute them
          automatically with real-time web search, calculations, and code execution.
        </p>
        <div className="plan-features">
          <div className="feature">🔍 Web Search</div>
          <div className="feature">🧮 Calculator</div>
          <div className="feature">💻 Code Exec</div>
          <div className="feature">💾 Memory</div>
        </div>
      </div>
    );
  }

  const trace = result?.trace;
  const totalTime = trace?.total_duration_ms
    ? `${(trace.total_duration_ms / 1000).toFixed(1)}s`
    : null;

  return (
    <div className="plan-container">
      {/* Header */}
      <div className="plan-header">
        <div className="plan-header-left">
          <h2 className="plan-title">
            {loading ? "⏳ Executing Plan..." : "🧠 Execution Plan"}
          </h2>
          {totalTime && (
            <span className="plan-time">⏱️ {totalTime}</span>
          )}
        </div>
        <div className="plan-header-right">
          {result?.plan && (
            <div className="plan-stats">
              <span className="stat done">
                ✅ {result.plan.filter((t) => t.status === "done").length}
              </span>
              <span className="stat failed">
                {result.plan.filter((t) => t.status === "failed").length > 0 &&
                  `❌ ${result.plan.filter((t) => t.status === "failed").length}`}
              </span>
              <span className="stat total">/ {result.plan.length} tasks</span>
            </div>
          )}
          {trace && (
            <button
              className={`trace-toggle ${showTrace ? "active" : ""}`}
              onClick={() => setShowTrace(!showTrace)}
            >
              📊 Trace
            </button>
          )}
        </div>
      </div>

      {/* Loading */}
      {loading && (
        <div className="plan-loading">
          <div className="spinner"></div>
          <p>Planner is decomposing your goal and executing agents...</p>
          <div className="loading-pills">
            <span className="pill">🧠 Planning</span>
            <span className="pill">💾 Recalling</span>
            <span className="pill">🔍 Searching</span>
            <span className="pill">📝 Writing</span>
          </div>
        </div>
      )}

      {/* Error */}
      {error && (
        <div className="plan-error">
          <strong>❌ Error:</strong> {error}
        </div>
      )}

      {/* Execution Trace */}
      {showTrace && trace && (
        <div className="trace-panel">
          <h3>📊 Execution Trace</h3>
          <div className="trace-summary">
            <span>Total: {(trace.total_duration_ms / 1000).toFixed(2)}s</span>
            <span>Nodes: {trace.node_count}</span>
          </div>
          <div className="trace-entries">
            {trace.entries?.map((entry, i) => (
              <div key={i} className={`trace-entry ${entry.status}`}>
                <span className="trace-node">{entry.node}</span>
                <span className="trace-status">{entry.status}</span>
                <span className="trace-duration">
                  {entry.duration_ms > 0 ? `${(entry.duration_ms / 1000).toFixed(2)}s` : "—"}
                </span>
                {entry.details && (
                  <span className="trace-details">{entry.details}</span>
                )}
              </div>
            ))}
          </div>
        </div>
      )}

      {/* Task List */}
      {result?.plan && (
        <div className="plan-tasks">
          {result.plan.map((task, index) => {
            const config = STATUS_CONFIG[task.status] || STATUS_CONFIG.pending;
            const agentConfig = AGENT_CONFIG[task.agent] || AGENT_CONFIG.researcher;
            const isExpanded = expandedTask === task.id;

            return (
              <div
                key={task.id}
                className={`task-card ${task.status}`}
                style={{ borderLeftColor: agentConfig.color }}
                onClick={() => setExpandedTask(isExpanded ? null : task.id)}
              >
                <div className="task-header">
                  <div className="task-left">
                    <span className="task-index">{index + 1}</span>
                    <span className="task-agent-icon">{agentConfig.icon}</span>
                    <div className="task-info">
                      <div className="task-agent-row">
                        <span className="task-agent">
                          {task.agent?.replace("_", " ")}
                        </span>
                        {agentConfig.tools.length > 0 && (
                          <div className="tool-badges">
                            {agentConfig.tools.map((t) => (
                              <span key={t} className="tool-badge">
                                {t === "web_search" ? "🌐" : t === "calculator" ? "🧮" : "🖥️"}
                              </span>
                            ))}
                          </div>
                        )}
                      </div>
                      <span className="task-desc">{task.description}</span>
                    </div>
                  </div>
                  <span
                    className="task-status"
                    style={{ color: config.color, background: config.bg }}
                  >
                    {config.icon} {config.label}
                  </span>
                </div>

                {/* Expanded Result */}
                {isExpanded && task.result && (
                  <div className="task-result">
                    <ReactMarkdown remarkPlugins={[remarkGfm]}>
                      {task.result}
                    </ReactMarkdown>
                  </div>
                )}
              </div>
            );
          })}
        </div>
      )}

      {/* Final Output */}
      {result?.final_output && (
        <div className="final-output">
          <h3>📋 Final Output</h3>
          <div className="final-content">
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
              {result.final_output}
            </ReactMarkdown>
          </div>
        </div>
      )}
    </div>
  );
}
