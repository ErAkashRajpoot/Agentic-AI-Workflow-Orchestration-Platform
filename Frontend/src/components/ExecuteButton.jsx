import React from "react";

export default function ExecuteButton({ onExecute }) {
  return (
    <button className="execute-btn" onClick={onExecute}>
      🚀 Run Flow
    </button>
  );
}
