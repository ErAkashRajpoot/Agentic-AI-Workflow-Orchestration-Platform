// Convert  nodes & edges into a linear pipeline
export function buildExecutionPipeline(nodes, edges) {
  // Sort nodes top-to-bottom using y-position
  const sortedNodes = [...nodes].sort((a, b) => a.position.y - b.position.y);

  // Build steps
  const steps = sortedNodes.map((node) => {
    const incoming = edges.filter((e) => e.target === node.id);
    const outgoing = edges.filter((e) => e.source === node.id);

    return {
      id: node.id,
      label: node.data.label,
      description: node.data.description,
      agentType: node.data.agentType,
      dependsOn: incoming.map((e) => e.source),
      outputsTo: outgoing.map((e) => e.target),
    };
  });

  return {
    steps,
    startNode: sortedNodes.length > 0 ? sortedNodes[0].id : null,
  };
}
