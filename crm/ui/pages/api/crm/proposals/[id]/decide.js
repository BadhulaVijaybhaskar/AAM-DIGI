// Next.js API route for proposal decisions
export default async function handler(req, res) {
  const CRM_API_URL = process.env.CRM_API_URL || 'http://localhost:8002';
  const { id } = req.query;
  
  if (req.method === 'POST') {
    try {
      const response = await fetch(`${CRM_API_URL}/crm/proposals/${id}/decide`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(req.body)
      });
      
      const data = await response.json();
      res.status(response.status).json(data);
    } catch (error) {
      res.status(500).json({ error: 'Failed to process decision' });
    }
  } else {
    res.setHeader('Allow', ['POST']);
    res.status(405).end(`Method ${req.method} Not Allowed`);
  }
}