import React from 'react';

const ConnectorCard = ({ connector, onInstall, isInstalled = false }) => {
  const getCategoryColor = (category) => {
    const colors = {
      advertising: 'bg-blue-100 text-blue-800',
      social: 'bg-green-100 text-green-800',
      ai: 'bg-purple-100 text-purple-800',
      email: 'bg-orange-100 text-orange-800'
    };
    return colors[category] || 'bg-gray-100 text-gray-800';
  };

  const formatPricing = (pricing) => {
    if (pricing.model === 'subscription') {
      return `$${pricing.rate}/month`;
    }
    return `$${pricing.rate} ${pricing.unit.replace('_', ' ')}`;
  };

  return (
    <div className="bg-white rounded-lg shadow-md p-6 hover:shadow-lg transition-shadow">
      <div className="flex justify-between items-start mb-4">
        <div>
          <h3 className="text-lg font-semibold">{connector.name}</h3>
          <span className={`inline-block px-2 py-1 rounded-full text-xs font-medium ${getCategoryColor(connector.category)}`}>
            {connector.category}
          </span>
        </div>
        <div className="text-right">
          <div className="text-sm font-medium text-gray-900">
            {formatPricing(connector.pricing)}
          </div>
          <div className="text-xs text-gray-500">v{connector.version}</div>
        </div>
      </div>

      <p className="text-gray-600 text-sm mb-4">{connector.description}</p>

      <div className="mb-4">
        <h4 className="text-sm font-medium text-gray-900 mb-2">Features</h4>
        <ul className="text-xs text-gray-600 space-y-1">
          {connector.features.slice(0, 3).map((feature, index) => (
            <li key={index} className="flex items-center">
              <span className="w-1 h-1 bg-gray-400 rounded-full mr-2"></span>
              {feature}
            </li>
          ))}
        </ul>
      </div>

      <div className="flex justify-between items-center">
        <div className="text-xs text-gray-500">
          {connector.installs || 0} installs
        </div>
        
        {isInstalled ? (
          <span className="bg-green-100 text-green-800 px-3 py-1 rounded-full text-xs font-medium">
            Installed
          </span>
        ) : (
          <button
            onClick={() => onInstall(connector.id)}
            className="bg-blue-600 text-white px-4 py-2 rounded hover:bg-blue-700 text-sm"
          >
            Install
          </button>
        )}
      </div>
    </div>
  );
};

export default ConnectorCard;