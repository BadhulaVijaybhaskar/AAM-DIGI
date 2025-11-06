import { useState } from 'react'
import Layout from '../components/Layout'
import { Plus, Mail, Clock, GitBranch } from 'lucide-react'

export default function EmailFunnel() {
  const [nodes, setNodes] = useState([
    { id: 1, type: 'trigger', title: 'New Subscriber', x: 100, y: 100 },
    { id: 2, type: 'email', title: 'Welcome Email', x: 100, y: 200 },
    { id: 3, type: 'delay', title: 'Wait 3 days', x: 100, y: 300 },
    { id: 4, type: 'email', title: 'Product Demo', x: 100, y: 400 }
  ])

  const [selectedNode, setSelectedNode] = useState(null)

  const getNodeIcon = (type) => {
    switch(type) {
      case 'email': return <Mail className="w-4 h-4" />
      case 'delay': return <Clock className="w-4 h-4" />
      case 'split': return <GitBranch className="w-4 h-4" />
      default: return <Plus className="w-4 h-4" />
    }
  }

  return (
    <Layout title="Email Funnel Designer">
      <div className="p-6">
        <div className="mb-6">
          <h1 className="text-3xl font-bold neural-text">Email Funnel Designer</h1>
          <p className="text-muted-foreground">Visual drip campaign builder</p>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-4 gap-6">
          <div className="quantum-card p-4 rounded-lg">
            <h3 className="font-semibold mb-4 text-foreground">Elements</h3>
            <div className="space-y-2">
              {['trigger', 'email', 'delay', 'split'].map(type => (
                <div key={type} className="p-3 border border-border/50 rounded-lg cursor-pointer hover:bg-accent/50 flex items-center gap-2 transition-colors">
                  {getNodeIcon(type)}
                  <span className="capitalize text-sm">{type}</span>
                </div>
              ))}
            </div>
          </div>

          <div className="lg:col-span-2 quantum-card rounded-lg">
            <div className="p-4 border-b border-border/50">
              <h3 className="font-semibold text-foreground">Canvas</h3>
            </div>
            <div className="p-4 h-96 relative bg-secondary/20">
              {nodes.map(node => (
                <div
                  key={node.id}
                  className={`absolute p-3 quantum-card rounded-lg cursor-pointer shadow-sm transition-all ${
                    selectedNode?.id === node.id ? 'border-primary shadow-lg' : 'border-border/50'
                  }`}
                  style={{ left: node.x, top: node.y }}
                  onClick={() => setSelectedNode(node)}
                >
                  <div className="flex items-center gap-2">
                    {getNodeIcon(node.type)}
                    <span className="text-sm font-medium">{node.title}</span>
                  </div>
                </div>
              ))}
            </div>
          </div>

          <div className="quantum-card p-4 rounded-lg">
            <h3 className="font-semibold mb-4 text-foreground">Properties</h3>
            {selectedNode ? (
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-muted-foreground mb-2">Title</label>
                  <input
                    type="text"
                    value={selectedNode.title}
                    className="w-full px-3 py-2 border border-border/50 bg-background rounded-lg text-sm focus:ring-2 focus:ring-primary/20"
                  />
                </div>
                {selectedNode.type === 'email' && (
                  <div>
                    <label className="block text-sm font-medium text-muted-foreground mb-2">Subject</label>
                    <input
                      type="text"
                      placeholder="Email subject..."
                      className="w-full px-3 py-2 border border-border/50 bg-background rounded-lg text-sm focus:ring-2 focus:ring-primary/20"
                    />
                  </div>
                )}
                {selectedNode.type === 'delay' && (
                  <div>
                    <label className="block text-sm font-medium text-muted-foreground mb-2">Delay (hours)</label>
                    <input
                      type="number"
                      placeholder="24"
                      className="w-full px-3 py-2 border border-border/50 bg-background rounded-lg text-sm focus:ring-2 focus:ring-primary/20"
                    />
                  </div>
                )}
              </div>
            ) : (
              <p className="text-muted-foreground text-sm">Select a node to edit properties</p>
            )}
          </div>
        </div>
      </div>
    </Layout>
  )
}