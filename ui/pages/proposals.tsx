import { useState, useEffect } from 'react'
import Layout from '../components/Layout'
import { CheckCircle, XCircle, Clock, Eye } from 'lucide-react'

export default function Proposals() {
  const [proposals, setProposals] = useState([])
  const [selectedProposal, setSelectedProposal] = useState(null)

  useEffect(() => {
    loadProposals()
    const interval = setInterval(loadProposals, 5000)
    return () => clearInterval(interval)
  }, [])

  const loadProposals = async () => {
    try {
      const response = await fetch('http://localhost:8002/crm/proposals')
      if (response.ok) {
        const data = await response.json()
        setProposals(data)
      }
    } catch (error) {
      console.error('Failed to load proposals:', error)
    }
  }

  const handleDecision = async (proposalId, action) => {
    try {
      await fetch(`http://localhost:8002/crm/proposals/${proposalId}/decide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          proposal_id: proposalId,
          user_id: 'dashboard_user',
          action: action,
          reason: `${action} from UI`
        })
      })
      loadProposals()
      setSelectedProposal(null)
    } catch (error) {
      console.error('Decision failed:', error)
    }
  }

  return (
    <Layout title="Proposals">
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-3xl font-bold text-gray-900">Proposals</h1>
          <p className="text-gray-600">Review and approve AI-generated proposals</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
          <div className="space-y-4">
            {proposals.map(proposal => (
              <div key={proposal.id} className="bg-white p-4 rounded-lg shadow-sm border">
                <div className="flex justify-between items-start mb-3">
                  <div>
                    <h3 className="font-semibold text-gray-900">{proposal.type.replace('_', ' ')}</h3>
                    <p className="text-sm text-gray-600">Agent: {proposal.agent}</p>
                  </div>
                  <span className={`px-2 py-1 rounded-full text-xs ${
                    proposal.status === 'pending' ? 'bg-yellow-100 text-yellow-800' :
                    proposal.status === 'approved' ? 'bg-green-100 text-green-800' :
                    'bg-red-100 text-red-800'
                  }`}>
                    {proposal.status}
                  </span>
                </div>
                
                <div className="text-sm text-gray-600 mb-3">
                  Risk: {(proposal.risk_score * 100).toFixed(0)}% | 
                  Budget: ${proposal.budget_impact}
                </div>

                <div className="flex gap-2">
                  <button
                    onClick={() => setSelectedProposal(proposal)}
                    className="flex-1 bg-blue-100 text-blue-600 px-3 py-2 rounded text-sm hover:bg-blue-200"
                  >
                    <Eye className="w-4 h-4 inline mr-1" />
                    Review
                  </button>
                  {proposal.status === 'pending' && (
                    <>
                      <button
                        onClick={() => handleDecision(proposal.id, 'approve')}
                        className="bg-green-600 text-white px-3 py-2 rounded text-sm hover:bg-green-700"
                      >
                        <CheckCircle className="w-4 h-4 inline mr-1" />
                        Approve
                      </button>
                      <button
                        onClick={() => handleDecision(proposal.id, 'reject')}
                        className="bg-red-600 text-white px-3 py-2 rounded text-sm hover:bg-red-700"
                      >
                        <XCircle className="w-4 h-4 inline mr-1" />
                        Reject
                      </button>
                    </>
                  )}
                </div>
              </div>
            ))}
          </div>

          {selectedProposal && (
            <div className="bg-white p-6 rounded-lg shadow-sm border">
              <h2 className="text-xl font-bold mb-4">Proposal Details</h2>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700">Type</label>
                  <p className="text-gray-900">{selectedProposal.type.replace('_', ' ')}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Agent</label>
                  <p className="text-gray-900">{selectedProposal.agent}</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Content</label>
                  <div className="bg-gray-50 p-3 rounded border">
                    <pre className="whitespace-pre-wrap text-sm">{JSON.stringify(selectedProposal.content, null, 2)}</pre>
                  </div>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Risk Assessment</label>
                  <p className="text-gray-900">{(selectedProposal.risk_score * 100).toFixed(0)}% risk score</p>
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700">Budget Impact</label>
                  <p className="text-gray-900">${selectedProposal.budget_impact}</p>
                </div>
              </div>
            </div>
          )}
        </div>
      </div>
    </Layout>
  )
}