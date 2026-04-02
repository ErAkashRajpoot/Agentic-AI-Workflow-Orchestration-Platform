import React from "react";
import { Handle, Position } from "reactflow";

export default function AgentNode({ data }) {
  return (
    <div className="agent-node">
      <div className="agent-header">{data.label || "Agent"}</div>
      <div className="agent-body">
        <p>{data.description || "No description"}</p>
        <span className="badge">{data.agentType || "default"}</span>
      </div>

      {/* Input Handle */}
      <Handle type="target" position={Position.Top} />

      {/* Output Handle */}
      <Handle type="source" position={Position.Bottom} />
    </div>
  );
}
