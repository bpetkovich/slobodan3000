import { useEffect, useState } from "react";
import type { NodeData, RelatedNode } from "../api/graph";
import { fetchRelated } from "../api/graph";

interface Props {
  node: NodeData;
  onClose: () => void;
}

export default function NodeDetail({ node, onClose }: Props) {
  const [related, setRelated] = useState<RelatedNode[]>([]);

  useEffect(() => {
    fetchRelated(node.id).then(setRelated).catch(console.error);
  }, [node.id]);

  return (
    <div
      style={{
        position: "absolute",
        right: 0,
        top: 0,
        width: 320,
        height: "100%",
        background: "#16213e",
        color: "#e0e0e0",
        padding: 20,
        overflowY: "auto",
        borderLeft: "1px solid #333",
      }}
    >
      <button
        onClick={onClose}
        style={{
          float: "right",
          background: "none",
          border: "none",
          color: "#999",
          fontSize: 18,
          cursor: "pointer",
        }}
      >
        x
      </button>
      <h2 style={{ margin: "0 0 8px" }}>{node.label}</h2>
      <p style={{ color: "#888", margin: "0 0 4px" }}>
        Type: {node.type} | ID: {node.id}
      </p>
      {node.content && (
        <p style={{ margin: "0 0 16px", fontSize: 14 }}>{node.content}</p>
      )}
      <h3 style={{ margin: "16px 0 8px" }}>Connections ({related.length})</h3>
      {related.length === 0 ? (
        <p style={{ color: "#666" }}>No connections yet</p>
      ) : (
        <ul style={{ listStyle: "none", padding: 0 }}>
          {related.map((r) => (
            <li
              key={r.edge_id}
              style={{
                padding: "8px 0",
                borderBottom: "1px solid #2a2a4a",
              }}
            >
              <strong>{r.node.label}</strong>
              <span style={{ color: "#888", marginLeft: 8 }}>
                w={r.weight.toFixed(2)}
              </span>
              {r.relationship && (
                <span style={{ color: "#6c63ff", marginLeft: 8 }}>
                  {r.relationship}
                </span>
              )}
            </li>
          ))}
        </ul>
      )}
    </div>
  );
}
