import React from "react";

export default function NodeToolbar({ selectedNode, onChange }) {
  if (!selectedNode) return null;

  return (
    <div className="nodetoolbar">
      <h3>Edit Node</h3>

      <label>Label</label>
      <input
        type="text"
        value={selectedNode.data.label}
        onChange={(e) =>
          onChange({ ...selectedNode.data, label: e.target.value })
        }
      />

      <label>Description</label>
      <textarea
        value={selectedNode.data.description}
        onChange={(e) =>
          onChange({ ...selectedNode.data, description: e.target.value })
        }
      />

      <label>Agent Type</label>
      <select
        value={selectedNode.data.agentType}
        onChange={(e) =>
          onChange({ ...selectedNode.data, agentType: e.target.value })
        }
      >
        <option value="researcher">Researcher</option>
        <option value="summarizer">Summarizer</option>
        <option value="code-writer">Code Writer</option>
        <option value="analysis">Analysis</option>
        <option value="custom">Custom</option>
      </select>
    </div>
  );
}
