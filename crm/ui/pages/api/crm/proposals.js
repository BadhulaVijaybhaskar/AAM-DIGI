// Next.js API route for proposals
export default async function handler(req, res) {
  const CRM_API_URL = process.env.CRM_API_URL || 'http://localhost:8002';
  
  if (req.method === 'GET') {
    try {
      const { status } = req.query;
      const url = status ? `${CRM_API_URL}/crm/proposals?status=${status}` : `${CRM_API_URL}/crm/proposals`;
      
      const response = await fetch(url);
      const data = await response.json();
      
      res.status(200).json(data);
    } catch (error) {
      res.status(500).json({ error: 'Failed to fetch proposals' });
    }
  } else {
    res.setHeader('Allow', ['GET']);
    res.status(405).end(`Method ${req.method} Not Allowed`);
  }
}