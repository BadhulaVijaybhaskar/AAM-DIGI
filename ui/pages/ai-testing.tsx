import { useState } from 'react'
import Layout from '../components/Layout'
import { Play, Brain, FileText, Target } from 'lucide-react'

export default function AITesting() {
  const [testType, setTestType] = useState('content')
  const [prompt, setPrompt] = useState('')
  const [result, setResult] = useState('')
  const [loading, setLoading] = useState(false)

  const runTest = async () => {
    setLoading(true)
    try {
      const response = await fetch(`http://localhost:8003/generate`, {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify({ 
          type: testType, 
          prompt: prompt,
          platform: 'test'
        })
      })
      const data = await response.json()
      setResult(data.content || JSON.stringify(data, null, 2))
    } catch (error) {
      setResult('Error: ' + error.message)
    }
    setLoading(false)
  }

  return (
    <Layout title="AI Testing">
      <div className="min-h-screen bg-gray-50">
        <div className="bg-white border-b">
          <div className="max-w-7xl mx-auto px-6 py-6">
            <div>
              <h1 className="text-3xl font-bold text-gray-900">AI Testing</h1>
              <p className="text-gray-600">Test AI content generation and proposals</p>
            </div>
          </div>
        </div>

        <div className="max-w-4xl mx-auto px-6 py-8">
          <div className="bg-white p-6 rounded-lg shadow-sm border">
            <div className="grid grid-cols-1 md:grid-cols-4 gap-4 mb-6">
              {[
                { id: 'content', label: 'Content', icon: FileText },
                { id: 'ad_copy', label: 'Ad Copy', icon: Target },
                { id: 'strategy', label: 'Strategy', icon: Brain },
                { id: 'proposal', label: 'Proposal', icon: Play }
              ].map(type => (
                <button
                  key={type.id}
                  onClick={() => setTestType(type.id)}
                  className={`p-4 rounded-lg border-2 transition-colors ${
                    testType === type.id 
                      ? 'border-blue-500 bg-blue-50 text-blue-700' 
                      : 'border-gray-200 hover:border-gray-300'
                  }`}
                >
                  <type.icon className="w-6 h-6 mx-auto mb-2" />
                  <div className="text-sm font-medium">{type.label}</div>
                </button>
              ))}
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Test Prompt
                </label>
                <textarea
                  value={prompt}
                  onChange={(e) => setPrompt(e.target.value)}
                  className="w-full px-3 py-2 border border-gray-300 rounded-lg h-32"
                  placeholder={`Enter your ${testType} generation prompt...`}
                />
              </div>

              <button
                onClick={runTest}
                disabled={loading || !prompt}
                className="bg-blue-600 text-white px-6 py-2 rounded-lg hover:bg-blue-700 disabled:opacity-50 flex items-center gap-2"
              >
                <Play className="w-4 h-4" />
                {loading ? 'Generating...' : 'Run Test'}
              </button>

              {result && (
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    AI Result
                  </label>
                  <div className="bg-gray-50 p-4 rounded-lg border">
                    <pre className="whitespace-pre-wrap text-sm">{result}</pre>
                  </div>
                </div>
              )}
            </div>
          </div>

          <div className="mt-8 bg-white p-6 rounded-lg shadow-sm border">
            <h3 className="text-lg font-semibold mb-4">Quick Tests</h3>
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[
                { label: 'Generate Blog Post', prompt: 'Write a blog post about AI in marketing' },
                { label: 'Create Ad Copy', prompt: 'Create Facebook ad copy for a new SaaS product' },
                { label: 'Marketing Strategy', prompt: 'Develop a Q4 marketing strategy for e-commerce' },
                { label: 'Campaign Proposal', prompt: 'Propose a retargeting campaign for abandoned carts' }
              ].map((test, i) => (
                <button
                  key={i}
                  onClick={() => setPrompt(test.prompt)}
                  className="text-left p-3 border rounded-lg hover:bg-gray-50"
                >
                  <div className="font-medium text-blue-600">{test.label}</div>
                  <div className="text-sm text-gray-600 mt-1">{test.prompt}</div>
                </button>
              ))}
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}