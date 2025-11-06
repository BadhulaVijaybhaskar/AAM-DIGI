import { useState } from 'react'
import Layout from '../components/Layout'
import { Upload, Image, Video, FileText, Eye } from 'lucide-react'

export default function Creatives() {
  const [assets, setAssets] = useState([
    { id: 1, name: 'hero-banner.jpg', type: 'image', size: '2.1 MB', usage: 5, lastUsed: '2 days ago' },
    { id: 2, name: 'product-demo.mp4', type: 'video', size: '15.3 MB', usage: 2, lastUsed: '1 week ago' },
    { id: 3, name: 'ad-copy-v1.txt', type: 'text', size: '1.2 KB', usage: 8, lastUsed: '1 day ago' }
  ])

  const [selectedAsset, setSelectedAsset] = useState(null)

  const getIcon = (type) => {
    switch(type) {
      case 'image': return <Image className="w-5 h-5 text-blue-500" />
      case 'video': return <Video className="w-5 h-5 text-purple-500" />
      default: return <FileText className="w-5 h-5 text-gray-500" />
    }
  }

  return (
    <Layout title="Creatives Studio">
      <div className="p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Creatives Studio</h1>
          <button className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center gap-2">
            <Upload className="w-4 h-4" />
            Upload Asset
          </button>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2">
            <div className="bg-white rounded-lg border">
              <div className="p-4 border-b">
                <h2 className="font-semibold">Asset Library</h2>
              </div>
              <div className="p-4">
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  {assets.map(asset => (
                    <div key={asset.id} className="border rounded-lg p-4 hover:bg-gray-50 cursor-pointer"
                         onClick={() => setSelectedAsset(asset)}>
                      <div className="flex items-center gap-3 mb-3">
                        {getIcon(asset.type)}
                        <div className="flex-1">
                          <h3 className="font-medium text-sm">{asset.name}</h3>
                          <p className="text-xs text-gray-500">{asset.size}</p>
                        </div>
                      </div>
                      <div className="text-xs text-gray-600">
                        <div>Used {asset.usage} times</div>
                        <div>Last used: {asset.lastUsed}</div>
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>
          </div>

          <div className="bg-white rounded-lg border">
            <div className="p-4 border-b">
              <h2 className="font-semibold">Asset Details</h2>
            </div>
            <div className="p-4">
              {selectedAsset ? (
                <div className="space-y-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Name</label>
                    <p className="text-sm">{selectedAsset.name}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Type</label>
                    <p className="text-sm capitalize">{selectedAsset.type}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Size</label>
                    <p className="text-sm">{selectedAsset.size}</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700">Usage</label>
                    <p className="text-sm">{selectedAsset.usage} times</p>
                  </div>
                  <button className="w-full bg-blue-600 text-white py-2 px-4 rounded-lg flex items-center justify-center gap-2">
                    <Eye className="w-4 h-4" />
                    Preview
                  </button>
                </div>
              ) : (
                <p className="text-gray-500 text-sm">Select an asset to view details</p>
              )}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}