import { useState } from 'react'
import Layout from '../components/Layout'
import { Bell, CheckCircle, AlertTriangle, Info } from 'lucide-react'

export default function Notifications() {
  const [notifications, setNotifications] = useState([
    { id: 1, type: 'success', title: 'Campaign Approved', message: 'Google Ads campaign has been approved and is now live', time: '5 min ago', read: false },
    { id: 2, type: 'warning', title: 'Budget Alert', message: 'Daily budget is 80% consumed', time: '15 min ago', read: false },
    { id: 3, type: 'info', title: 'New Proposal', message: 'Content agent submitted new blog post proposal', time: '1 hour ago', read: true },
    { id: 4, type: 'error', title: 'Execution Failed', message: 'LinkedIn campaign execution failed due to API error', time: '2 hours ago', read: true }
  ])

  const markAsRead = (id) => {
    setNotifications(notifications.map(n => n.id === id ? {...n, read: true} : n))
  }

  const markAllRead = () => {
    setNotifications(notifications.map(n => ({...n, read: true})))
  }

  const getIcon = (type) => {
    switch(type) {
      case 'success': return <CheckCircle className="w-5 h-5 text-green-500" />
      case 'warning': return <AlertTriangle className="w-5 h-5 text-yellow-500" />
      case 'error': return <AlertTriangle className="w-5 h-5 text-red-500" />
      default: return <Info className="w-5 h-5 text-blue-500" />
    }
  }

  return (
    <Layout title="Notifications">
      <div className="p-6">
        <div className="flex justify-between items-center mb-6">
          <h1 className="text-3xl font-bold">Notification Center</h1>
          <button onClick={markAllRead} className="bg-blue-600 text-white px-4 py-2 rounded-lg">
            Mark All Read
          </button>
        </div>

        <div className="space-y-4">
          {notifications.map(notification => (
            <div key={notification.id} className={`bg-white p-4 rounded-lg border ${
              !notification.read ? 'border-l-4 border-l-blue-500' : ''
            }`}>
              <div className="flex items-start gap-3">
                {getIcon(notification.type)}
                <div className="flex-1">
                  <div className="flex justify-between items-start">
                    <h3 className={`font-medium ${!notification.read ? 'text-gray-900' : 'text-gray-600'}`}>
                      {notification.title}
                    </h3>
                    <span className="text-xs text-gray-500">{notification.time}</span>
                  </div>
                  <p className="text-sm text-gray-600 mt-1">{notification.message}</p>
                  {!notification.read && (
                    <button 
                      onClick={() => markAsRead(notification.id)}
                      className="text-xs text-blue-600 hover:text-blue-800 mt-2"
                    >
                      Mark as read
                    </button>
                  )}
                </div>
              </div>
            </div>
          ))}
        </div>
      </div>
    </Layout>
  )
}