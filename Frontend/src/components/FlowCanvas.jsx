import React, { useCallback, useState } from "react";
import ReactFlow, {
  addEdge,
  Background,
  Controls,
  useNodesState,
  useEdgesState
} from "reactflow";

import "reactflow/dist/style.css";
import DisplayTextUI from "./DisplayTextUI";

export default function FlowCanvas({ onFlowRun, flowResult, loading, error }) {
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);
  const [prompt, setPrompt] = useState("");

  const onConnect = useCallback(
    (connection) => setEdges((eds) => addEdge(connection, eds)),
    []
  );

  const onDrop = useCallback(
    (event) => {
      event.preventDefault();
      const agentId = event.dataTransfer.getData("application/reactflow");
      if (!agentId) return;

      const position = {
        x: event.clientX - 350,
        y: event.clientY - 50
      };

      const newNode = {
        id: `${agentId}-${Date.now()}`,
        type: "default",
        position,
        data: { label: agentId }
      };

      setNodes((nds) => nds.concat(newNode));
    },
    [setNodes]
  );

  const onDragOver = (event) => {
    event.preventDefault();
    event.dataTransfer.dropEffect = "move";
  };

  const runFlow = () => {
    if (!prompt.trim()) {
      alert("Please enter a prompt");
      return;
    }

    if (nodes.length === 0) {
      alert("Please add at least one agent to the flow");
      return;
    }

    // Format payload correctly for backend
    const payload = {
      prompt: prompt,
      agents: nodes.map((n) => ({
        agent: n.data.label,
        instructions: prompt
      })),
      mode: "sequential"
    };

    onFlowRun(payload);
  };

  return (
    <div style={{ flex: 1, height: "100%", display: "flex", flexDirection: "column" }}>
      <div style={styles.topBar}>
        <input
          type="text"
          placeholder="Enter your prompt..."
          value={prompt}
          onChange={(e) => setPrompt(e.target.value)}
          onKeyPress={(e) => e.key === "Enter" && runFlow()}
          style={styles.promptInput}
        />
        <button 
          className="run-flow-btn" 
          onClick={runFlow}
          disabled={loading}
          style={styles.runBtn}
        >
          {loading ? "Running..." : "🚀 Run Flow"}
        </button>
      </div>

      <ReactFlow
        nodes={nodes}
        edges={edges}
        onDrop={onDrop}
        onDragOver={onDragOver}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        onConnect={onConnect}
        fitView
        style={{ flex: 1 }}
      >
        <Background />
        <Controls />
      </ReactFlow>

      {error && (
        <div style={styles.errorPanel}>
          <h3>❌ Error</h3>
          <p>{error}</p>
        </div>
      )}

      {/* {flowResult && (
        <div style={styles.resultPanel}>
          <h3>✅ Result</h3>
          <pre style={{whiteSpace:"pre-wrap"}}>{JSON.stringify(flowResult, null, 2)}</pre>
        </div>
      )} */}
      {flowResult && (<DisplayTextUI result={flowResult} />)}

    </div>
  );
}

const styles = {
  topBar: {
    display: "flex",
    gap: "10px",
    padding: "15px",
    backgroundColor: "#f5f5f5",
    borderBottom: "1px solid #ddd",
    alignItems: "center"
  },
  promptInput: {
    flex: 1,
    padding: "10px",
    fontSize: "14px",
    border: "1px solid #ccc",
    borderRadius: "4px",
    fontFamily: "inherit"
  },
  runBtn: {
    padding: "10px 20px",
    backgroundColor: "#007bff",
    color: "white",
    border: "none",
    borderRadius: "4px",
    cursor: "pointer",
    fontSize: "14px",
    fontWeight: "bold"
  },
  resultPanel: {
    padding: "15px",
    backgroundColor: "#e8f5e9",
    borderTop: "1px solid #4caf50",
    maxHeight: "276px",
    overflowY: "auto",
    borderRadius: "4px",
    margin: "10px"
  },
  errorPanel: {
    padding: "15px",
    backgroundColor: "#ffebee",
    borderTop: "1px solid #f44336",
    color: "#c62828",
    borderRadius: "4px",
    margin: "10px"
  }
};
