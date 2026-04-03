const BASE = "/api";

export interface NodeData {
  id: number;
  label: string;
  type: string;
  content: string | null;
  created_at: string;
}

export interface EdgeData {
  id: number;
  source_id: number;
  target_id: number;
  weight: number;
  relationship_label: string | null;
  created_at: string;
  updated_at: string;
}

export interface GraphData {
  nodes: NodeData[];
  edges: EdgeData[];
}

export interface RelatedNode {
  node: NodeData;
  weight: number;
  relationship: string | null;
  edge_id: number;
}

export async function fetchGraph(): Promise<GraphData> {
  const res = await fetch(`${BASE}/graph`);
  if (!res.ok) throw new Error("Failed to fetch graph");
  return res.json();
}

export async function fetchNodes(): Promise<NodeData[]> {
  const res = await fetch(`${BASE}/nodes`);
  if (!res.ok) throw new Error("Failed to fetch nodes");
  return res.json();
}

export async function createNode(label: string, type = "text", content?: string): Promise<NodeData> {
  const res = await fetch(`${BASE}/nodes`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ label, type, content }),
  });
  if (!res.ok) throw new Error("Failed to create node");
  return res.json();
}

export async function createEdge(
  source_id: number,
  target_id: number,
  weight = 0.5,
  relationship_label?: string
): Promise<EdgeData> {
  const res = await fetch(`${BASE}/edges`, {
    method: "POST",
    headers: { "Content-Type": "application/json" },
    body: JSON.stringify({ source_id, target_id, weight, relationship_label }),
  });
  if (!res.ok) throw new Error("Failed to create edge");
  return res.json();
}

export async function fetchRelated(nodeId: number): Promise<RelatedNode[]> {
  const res = await fetch(`${BASE}/nodes/${nodeId}/related`);
  if (!res.ok) throw new Error("Failed to fetch related nodes");
  return res.json();
}
