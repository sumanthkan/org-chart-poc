import { memo } from 'react';
import { Handle, Position } from '@xyflow/react';
import { User } from 'lucide-react';

export const CustomNode = memo(({ data }) => {
  return (
    <div className="custom-node">
      <Handle type="target" position={Position.Top} className="handle-target" />
      
      <div className="node-content">
        <div className="avatar-wrapper">
          <User size={18} className="avatar-icon" />
        </div>
        
        <div className="text-wrapper">
          <div className="node-name">{data.label}</div>
          <div className="node-title">{data.title}</div>
          <div className="node-department">{data.department}</div>
        </div>
      </div>
      
      <Handle type="source" position={Position.Bottom} className="handle-source" />
    </div>
  );
});

CustomNode.displayName = 'CustomNode';
