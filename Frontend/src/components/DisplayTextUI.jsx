import React, { useState } from "react";
import { X } from "lucide-react";
import "./DisplayTextUI.css";
import ReactMarkdown from "react-markdown";
import remarkGfm from "remark-gfm";

export default function DisplayTextUI({ result }) {
  const [showModal, setShowModal] = useState(false);
  console.log(result.results);

  return (
    <div className="page-container">
      <div className="card">
        <div className="content">
          <h1 className="title">
            Result: {result.execution_mode}
          </h1>

          <p className="description">
            {/* {result.final_output.result} */}
            <ReactMarkdown remarkPlugins={[remarkGfm]}>
            {result.final_output.result}
            </ReactMarkdown>
          </p>

          <button className="primary-btn" onClick={() => setShowModal(true)}>
            View Details
          </button>
        </div>
      </div>

      {showModal && (
        <div className="modal-overlay">
          <div className="modal">
            <div className="modal-header">
              <h2>Detailed Information</h2>
              <button className="icon-btn" onClick={() => setShowModal(false)}>
                <X size={22} />
              </button>
            </div>

            <div className="modal-body">
              <div className="notes">
                {result.results.map((agentObj, index) => (
                    <div key={index} className="agent-block" style={{borderBottom: "1px solid gray"}}>
                    <p><strong>Agent:</strong> {agentObj.agent}</p>
                    <p><strong>Role:</strong> {agentObj.role}</p>
                    <p><strong>Goal:</strong> {agentObj.goal}</p>
                    <p><strong>Output:</strong> {agentObj.output.result}</p>
                    </div>
                ))}
              </div>

              <button className="primary-btn" onClick={() => setShowModal(false)}>
                Close
              </button>
            </div>
          </div>
        </div>
      )}
    </div>
  );
}
