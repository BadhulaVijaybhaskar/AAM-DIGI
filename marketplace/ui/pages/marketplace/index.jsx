import React, { useState, useEffect } from 'react';
import ConnectorCard from '../../components/ConnectorCard';

const MarketplacePage = () => {
  const [connectors, setConnectors] = useState([]);
  const [installedConnectors, setInstalledConnectors] = useState([]);
  const [loading, setLoading] = useState(true);
  const [filter, setFilter] = useState('all');

  useEffect(() => {
    fetchConnectors();
    fetchInstalledConnectors();
  }, []);

  const fetchConnectors = async () => {
    try {
      const response = await fetch('/api/marketplace/connectors');
      const data = await response.json();
      setConnectors(data.connectors || []);
    } catch (error) {
      console.error('Failed to fetch connectors:', error);
    } finally {
      setLoading(false);
    }
  };

  const fetchInstalledConnectors = async () => {
    try {
      const tenantId = 'current-tenant'; // TODO: Get from auth context
      const response = await fetch(`/api/marketplace/tenants/${tenantId}/connectors`);
      const data = await response.json();
      setInstalledConnectors(data.connectors?.map(c => c.connector_id) || []);
    } catch (error) {
      console.error('Failed to fetch installed connectors:', error);
    }
  };

  const handleInstall = async (connectorId) => {
    try {
      const response = await fetch('/api/marketplace/install', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({
          tenant_id: 'current-tenant', // TODO: Get from auth context
          connector_id: connectorId,
          config: {}
        })
      });

      if (response.ok) {
        setInstalledConnectors(prev => [...prev, connectorId]);
      }
    } catch (error) {
      console.error('Failed to install connector:', error);
    }
  };

  const filteredConnectors = connectors.filter(connector => 
    filter === 'all' || connector.category === filter
  );

  const categories = ['all', 'advertising', 'social', 'ai', 'email'];

  if (loading) return <div className="p-6">Loading connectors...</div>;

  return (
    <div className="p-6">
      <div className="flex justify-between items-center mb-6">
        <h1 className="text-2xl font-bold">Connector Marketplace</h1>
        <div className="text-sm text-gray-600">
          {connectors.length} connectors available
        </div>
      </div>

      <div className="flex gap-2 mb-6">
        {categories.map(category => (
          <button
            key={category}
            onClick={() => setFilter(category)}
            className={`px-4 py-2 rounded ${
              filter === category 
                ? 'bg-blue-600 text-white' 
                : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
            }`}
          >
            {category.charAt(0).toUpperCase() + category.slice(1)}
          </button>
        ))}
      </div>

      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 gap-6">
        {filteredConnectors.map(connector => (
          <ConnectorCard
            key={connector.id}
            connector={connector}
            onInstall={handleInstall}
            isInstalled={installedConnectors.includes(connector.id)}
          />
        ))}
      </div>

      {filteredConnectors.length === 0 && (
        <div className="text-center py-12 text-gray-500">
          No connectors found for category: {filter}
        </div>
      )}
    </div>
  );
};

export default MarketplacePage;