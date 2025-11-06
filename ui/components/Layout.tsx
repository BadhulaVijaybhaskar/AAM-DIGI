import { ReactNode } from 'react'
import Head from 'next/head'
import Link from 'next/link'
import { useRouter } from 'next/router'
import { Home, Activity, Zap, Brain, Settings, Users, BarChart3, TestTube, Play, Bot, DollarSign, ShoppingCart, Image, FileText, Mail, Bell, Shield } from 'lucide-react'

interface LayoutProps {
  children: ReactNode
  title?: string
}

const navigation = [
  { name: 'Dashboard', href: '/', icon: Home },
  { name: 'Campaigns', href: '/campaigns', icon: Activity },
  { name: 'Proposals', href: '/proposals', icon: Brain },
  { name: 'Execution', href: '/execution', icon: Play },
  { name: 'Agents', href: '/agents', icon: Bot },
  { name: 'Analytics', href: '/analytics', icon: BarChart3 },
  { name: 'Budget Planner', href: '/budget-planner', icon: DollarSign },
  { name: 'Connectors', href: '/connectors', icon: Zap },
  { name: 'Marketplace', href: '/marketplace', icon: ShoppingCart },
  { name: 'Creatives', href: '/creatives', icon: Image },
  { name: 'Content Editor', href: '/content-editor', icon: FileText },
  { name: 'Email Funnel', href: '/email-funnel', icon: Mail },
  { name: 'AI Testing', href: '/ai-testing', icon: TestTube },
  { name: 'Notifications', href: '/notifications', icon: Bell },
  { name: 'Audit Trail', href: '/audit', icon: Shield },
  { name: 'Users', href: '/users', icon: Users },
  { name: 'Settings', href: '/settings', icon: Settings },
]

export default function Layout({ children, title = 'AAM Platform' }: LayoutProps) {
  const router = useRouter()

  return (
    <>
      <Head>
        <title>{title}</title>
        <meta name="description" content="Autonomous Advertising & Marketing Platform" />
        <link rel="icon" href="/favicon.ico" />
      </Head>
      <div className="flex h-screen bg-background">
        <nav className="w-64 bg-card/95 backdrop-blur-sm border-r border-border/50 shadow-sm">
          <div className="p-6">
            <div className="flex items-center gap-3">
              <div className="relative">
                <img src="/aam-logo.svg" alt="AAM" className="w-8 h-8" />
                <div className="absolute -top-1 -right-1 w-3 h-3 bg-emerald-500 rounded-full animate-pulse" />
              </div>
              <h1 className="text-xl font-bold neural-text">ATOM</h1>
            </div>
          </div>
          <div className="px-3">
            {navigation.map((item) => {
              const isActive = router.pathname === item.href
              return (
                <Link
                  key={item.name}
                  href={item.href}
                  className={`flex items-center px-3 py-2 mb-1 rounded-lg text-sm font-medium transition-all ${
                    isActive
                      ? 'bg-gradient-to-r from-teal-500/10 to-violet-500/10 text-primary border border-primary/20 shadow-sm'
                      : 'text-muted-foreground hover:text-foreground hover:bg-accent/50'
                  }`}
                >
                  <item.icon className="w-5 h-5 mr-3" />
                  {item.name}
                </Link>
              )
            })}
          </div>
        </nav>
        <main className="flex-1 overflow-auto bg-gradient-to-br from-background via-background/95 to-secondary/20">{children}</main>
      </div>
    </>
  )
}