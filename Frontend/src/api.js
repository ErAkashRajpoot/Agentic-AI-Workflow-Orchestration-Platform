const API_BASE = import.meta.env.VITE_API_BASE || "http://localhost:8000"

/**
 * Run a manual sequential flow (backward compat).
 * POST /api/run_flow
 */
export async function runFlow(payload) {
  try {
    const res = await fetch(`${API_BASE}/api/run_flow`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(payload)
    })
    return await res.json()
  } catch (error) {
    return { ok: false, error: error.message }
  }
}

/**
 * Run the autonomous agentic flow (planner + orchestrator).
 * POST /api/run_agentic
 */
export async function runAgentic(prompt) {
  try {
    const res = await fetch(`${API_BASE}/api/run_agentic`, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ prompt })
    })
    return await res.json()
  } catch (error) {
    return { ok: false, error: error.message }
  }
}

/**
 * Get backend status (LLM provider info).
 * GET /api/status
 */
export async function getStatus() {
  try {
    const res = await fetch(`${API_BASE}/api/status`)
    return await res.json()
  } catch (error) {
    return { status: "offline", error: error.message }
  }
}
