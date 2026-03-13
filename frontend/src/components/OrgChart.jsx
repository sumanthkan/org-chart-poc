import React, { useCallback, useMemo, useEffect } from 'react';
import {
  ReactFlow,
  MiniMap,
  Controls,
  Background,
  useNodesState,
  useEdgesState,
  Panel
} from '@xyflow/react';
import '@xyflow/react/dist/style.css';
import dagre from 'dagre';

import { CustomNode } from './CustomNode';

// Dagre Layout configuration
const getLayoutedElements = (nodes, edges, direction = 'TB') => {
  const dagreGraph = new dagre.graphlib.Graph();
  dagreGraph.setDefaultEdgeLabel(() => ({}));

  // Define graph layout settings
  dagreGraph.setGraph({ 
    rankdir: direction,
    nodesep: 80,   // horizontal space between nodes
    ranksep: 100,  // vertical space between levels
    marginx: 50,
    marginy: 50
  });

  // Add nodes to dagre graph
  nodes.forEach((node) => {
    // Estimating standard component size (width: 280, height: 100)
    dagreGraph.setNode(node.id, { width: 280, height: 100 });
  });

  // Add edges
  edges.forEach((edge) => {
    dagreGraph.setEdge(edge.source, edge.target);
  });

  // Compute the layout
  dagre.layout(dagreGraph);

  // Return formatted array mapping dagre points back to react-flow
  const layoutedNodes = nodes.map((node) => {
    const nodeWithPosition = dagreGraph.node(node.id);
    return {
      ...node,
      targetPosition: 'top',
      sourcePosition: 'bottom',
      position: {
        x: nodeWithPosition.x - 280 / 2, // Center the component horizontally
        y: nodeWithPosition.y - 100 / 2  // Center vertically
      },
    };
  });

  return { layoutedNodes, layoutedEdges: edges };
};

export function OrgChart({ initialData }) {
  const nodeTypes = useMemo(() => ({ custom: CustomNode }), []);
  
  const [nodes, setNodes, onNodesChange] = useNodesState([]);
  const [edges, setEdges, onEdgesChange] = useEdgesState([]);

  useEffect(() => {
    if (initialData && initialData.nodes) {
      // 1. Transform basic backend format into React Flow specifics
      const formattedNodes = initialData.nodes.map(n => ({
        id: n.id,
        type: 'custom',
        data: { 
            label: n.label, 
            title: n.title, 
            department: n.department
        },
        position: { x: 0, y: 0 } // Replaced by dagre layout below
      }));

      const formattedEdges = (initialData.edges || []).map(e => ({
        id: `e${e.source}-${e.target}`,
        source: String(e.source),
        target: String(e.target),
        type: 'smoothstep',
        animated: true,
        style: { stroke: '#4f46e5', strokeWidth: 2 }
      }));

      // 2. Compute absolute X/Y layout
      const { layoutedNodes, layoutedEdges } = getLayoutedElements(formattedNodes, formattedEdges);
      
      setNodes(layoutedNodes);
      setEdges(layoutedEdges);
    }
  }, [initialData, setNodes, setEdges]);

  if (!nodes || nodes.length === 0) {
    return <div className="empty-state">No chart data available...</div>;
  }

  return (
    <div className="flow-wrapper">
      <ReactFlow
        nodes={nodes}
        edges={edges}
        onNodesChange={onNodesChange}
        onEdgesChange={onEdgesChange}
        nodeTypes={nodeTypes}
        fitView
        fitViewOptions={{ padding: 0.2, minZoom: 0.1 }}
        minZoom={0.05}
        maxZoom={1.5}
        attributionPosition="bottom-left"
      >
        <Background color="#ccc" gap={16} />
        <Controls />
        <MiniMap zoomable pannable 
          nodeColor={(n) => {
            return '#6366f1'; 
          }}
        />
        <Panel position="top-right" className="chart-panel-stats">
            <div>Employees: {nodes.length}</div>
        </Panel>
      </ReactFlow>
    </div>
  );
}
