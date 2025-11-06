import { useState } from 'react'
import Layout from '../components/Layout'
import { Save, Eye, Calendar, Hash } from 'lucide-react'

export default function ContentEditor() {
  const [content, setContent] = useState({
    title: '',
    body: '',
    keywords: '',
    metaDescription: '',
    publishDate: ''
  })

  const [seoScore, setSeoScore] = useState(75)

  const saveContent = async () => {
    try {
      await fetch('http://localhost:8003/content/save', {
        method: 'POST',
        headers: { 'Content-Type': 'application/json' },
        body: JSON.stringify(content)
      })
      alert('Content saved successfully!')
    } catch (error) {
      console.error('Save failed:', error)
    }
  }

  return (
    <Layout title="Content Editor">
      <div className="p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Content Editor</h1>
          <div className="flex gap-2">
            <button className="bg-gray-600 text-white px-4 py-2 rounded-lg flex items-center gap-2">
              <Eye className="w-4 h-4" />
              Preview
            </button>
            <button onClick={saveContent} className="bg-blue-600 text-white px-4 py-2 rounded-lg flex items-center gap-2">
              <Save className="w-4 h-4" />
              Save
            </button>
          </div>
        </div>

        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          <div className="lg:col-span-2 space-y-6">
            <div className="bg-white p-6 rounded-lg border">
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Title</label>
                  <input
                    type="text"
                    value={content.title}
                    onChange={(e) => setContent({...content, title: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg"
                    placeholder="Enter article title..."
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Content</label>
                  <textarea
                    value={content.body}
                    onChange={(e) => setContent({...content, body: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg h-96"
                    placeholder="Write your content in Markdown..."
                  />
                </div>
              </div>
            </div>
          </div>

          <div className="space-y-6">
            <div className="bg-white p-6 rounded-lg border">
              <h3 className="font-semibold mb-4">SEO Settings</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Keywords</label>
                  <input
                    type="text"
                    value={content.keywords}
                    onChange={(e) => setContent({...content, keywords: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm"
                    placeholder="keyword1, keyword2"
                  />
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Meta Description</label>
                  <textarea
                    value={content.metaDescription}
                    onChange={(e) => setContent({...content, metaDescription: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm h-20"
                    placeholder="Brief description for search results..."
                  />
                </div>

                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">SEO Score</label>
                  <div className="flex items-center gap-2">
                    <div className="flex-1 bg-gray-200 rounded-full h-2">
                      <div className="bg-green-500 h-2 rounded-full" style={{width: `${seoScore}%`}}></div>
                    </div>
                    <span className="text-sm font-medium">{seoScore}/100</span>
                  </div>
                </div>
              </div>
            </div>

            <div className="bg-white p-6 rounded-lg border">
              <h3 className="font-semibold mb-4">Publishing</h3>
              <div className="space-y-4">
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">Publish Date</label>
                  <input
                    type="datetime-local"
                    value={content.publishDate}
                    onChange={(e) => setContent({...content, publishDate: e.target.value})}
                    className="w-full px-3 py-2 border rounded-lg text-sm"
                  />
                </div>
                
                <button className="w-full bg-green-600 text-white py-2 px-4 rounded-lg flex items-center justify-center gap-2">
                  <Calendar className="w-4 h-4" />
                  Schedule Publish
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>
    </Layout>
  )
}