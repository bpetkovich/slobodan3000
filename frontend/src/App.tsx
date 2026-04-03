import { useCallback, useEffect, useState } from "react";
import type { GraphData, NodeData } from "./api/graph";
import { fetchGraph } from "./api/graph";
import GraphView from "./components/GraphView";
import NodeDetail from "./components/NodeDetail";

export default function App() {
  const [graph, setGraph] = useState<GraphData>({ nodes: [], edges: [] });
  const [selectedNode, setSelectedNode] = useState<NodeData | null>(null);

  useEffect(() => {
    fetchGraph().then(setGraph).catch(console.error);
  }, []);

  const handleNodeClick = useCallback((node: NodeData) => {
    setSelectedNode(node);
  }, []);

  return (
    <div style={{ width: "100vw", height: "100vh", position: "relative", overflow: "hidden" }}>
      <div
        style={{
          position: "absolute",
          top: 16,
          left: 16,
          zIndex: 10,
          color: "#e0e0e0",
          fontFamily: "monospace",
        }}
      >
        <h1 style={{ margin: 0, fontSize: 20 }}>Slobodan3000</h1>
        <p style={{ margin: "4px 0 0", fontSize: 12, color: "#888" }}>
          {graph.nodes.length} nodes / {graph.edges.length} edges
        </p>
      </div>
      <GraphView data={graph} onNodeClick={handleNodeClick} />
      {selectedNode && (
        <NodeDetail node={selectedNode} onClose={() => setSelectedNode(null)} />
      )}
    </div>
  );
}
