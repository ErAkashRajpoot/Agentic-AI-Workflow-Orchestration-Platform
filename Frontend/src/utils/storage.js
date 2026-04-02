const STORAGE_KEY = "agent_flow_builder_v1";

export function saveFlow(flow) {
  try {
    localStorage.setItem(STORAGE_KEY, JSON.stringify(flow));
    return true;
  } catch (e) {
    console.error("Failed to save flow:", e);
    return false;
  }
}

export function loadFlow() {
  try {
    const raw = localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    return JSON.parse(raw);
  } catch (e) {
    console.error("Failed to load flow:", e);
    return null;
  }
}
