import React from 'react';

const ProposalCard = ({ proposal, onDecision }) => {
  const getRiskColor = (score) => {
    if (score < 0.3) return 'text-green-600';
    if (score < 0.7) return 'text-yellow-600';
    return 'text-red-600';
  };

  const formatCurrency = (amount) => `$${amount?.toLocaleString() || 0}`;

  return (
    <div className="bg-white rounded-lg shadow-md p-6 mb-4">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-semibold">{proposal.type.replace('_', ' ')}</h3>
          <p className="text-sm text-gray-600">Agent: {proposal.agent}</p>
          <p className="text-xs text-gray-500">ID: {proposal.id}</p>
        </div>
        <div className="text-right">
          <span className={`text-sm font-medium ${getRiskColor(proposal.risk_score)}`}>
            Risk: {(proposal.risk_score * 100).toFixed(0)}%
          </span>
          <p className="text-xs text-gray-500">{new Date(proposal.created_at).toLocaleDateString()}</p>
        </div>
      </div>

      <div className="mb-4">
        <h4 className="font-medium mb-2">Proposal Details</h4>
        <div className="bg-gray-50 p-3 rounded text-sm">
          {proposal.payload_json?.budget && (
            <p><strong>Budget:</strong> {formatCurrency(proposal.payload_json.budget)}</p>
          )}
          {proposal.payload_json?.topic && (
            <p><strong>Topic:</strong> {proposal.payload_json.topic}</p>
          )}
          {proposal.payload_json?.platform && (
            <p><strong>Platform:</strong> {proposal.payload_json.platform}</p>
          )}
        </div>
      </div>

      {proposal.est_metrics_json && Object.keys(proposal.est_metrics_json).length > 0 && (
        <div className="mb-4">
          <h4 className="font-medium mb-2">Estimated Metrics</h4>
          <div className="grid grid-cols-2 gap-2 text-sm">
            {Object.entries(proposal.est_metrics_json).map(([key, value]) => (
              <div key={key} className="bg-blue-50 p-2 rounded">
                <span className="font-medium">{key.replace('_', ' ')}:</span> {value}
              </div>
            ))}
          </div>
        </div>
      )}

      <div className="flex gap-2">
        <button
          onClick={() => onDecision(proposal.id, 'approve')}
          className="bg-green-600 text-white px-4 py-2 rounded hover:bg-green-700"
        >
          Approve
        </button>
        <button
          onClick={() => onDecision(proposal.id, 'reject')}
          className="bg-red-600 text-white px-4 py-2 rounded hover:bg-red-700"
        >
          Reject
        </button>
        <button
          onClick={() => onDecision(proposal.id, 'edit')}
          className="bg-yellow-600 text-white px-4 py-2 rounded hover:bg-yellow-700"
        >
          Edit
        </button>
        <button
          onClick={() => onDecision(proposal.id, 'escalate')}
          className="bg-gray-600 text-white px-4 py-2 rounded hover:bg-gray-700"
        >
          Escalate
        </button>
      </div>
    </div>
  );
};

export default ProposalCard;