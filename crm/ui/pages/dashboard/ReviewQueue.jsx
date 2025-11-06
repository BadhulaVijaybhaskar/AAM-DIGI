import React, { useState, useEffect } from 'react';
import ProposalCard from '../../components/ProposalCard';

const ReviewQueue = () => {
  const [proposals, setProposals] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('pending');

  useEffect(() => {
    fetchProposals();
  }, [filter]);

  const fetchProposals = async () => {
    try {
      const response = await fetch(`/api/crm/proposals?status=${filter}`);
      const data = await response.json();
      setProposals(data);
    } catch (error) {
      console.error('Failed to fetch proposals:', error);
    } finally {
      setLoading(false);
    }
  };

  const handleDecision = async (proposalId, action) => {
    try {
      const response = await fetch(`/api/crm/proposals/${proposalId}/decide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          proposal_id: proposalId,
          user_id: 'current_user', // TODO: Get from auth context
          action,
          reason: action === 'reject' ? 'Manual review decision' : ''
        })
      });

      if (response.ok) {
        // Remove from current view or refresh
        setProposals(prev => prev.filter(p => p.id !== proposalId));
      }
    } catch (error) {
      console.error('Failed to process decision:', error);
    }
  };

  if (loading) return <div className="p-6">Loading proposals...</div>;

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Proposal Review Queue</h1>
        <div className="flex gap-2">
          {['pending', 'approved', 'rejected'].map(status => (
            <button
              key={status}
              onClick={() => setFilter(status)}
              className={`px-4 py-2 rounded ${
                filter === status 
                  ? 'bg-blue-600 text-white' 
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              {status.charAt(0).toUpperCase() + status.slice(1)}
            </button>
          ))}
        </div>
      </div>

      {proposals.length === 0 ? (
        <div className="text-center py-12 text-gray-500">
          No {filter} proposals found
        </div>
      ) : (
        <div className="space-y-4">
          {proposals.map(proposal => (
            <ProposalCard
              key={proposal.id}
              proposal={proposal}
              onDecision={handleDecision}
            />
          ))}
        </div>
      )}
    </div>
  );
};

export default ReviewQueue;