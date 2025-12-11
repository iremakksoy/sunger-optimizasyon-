import { useEffect, useState } from 'react'
import { dashboardAPI } from '../utils/api'
import { 
  ShoppingCartIcon, 
  CubeIcon, 
  ChartBarIcon,
  SparklesIcon 
} from '@heroicons/react/24/outline'
import { Link } from 'react-router-dom'

export default function Dashboard() {
  const [stats, setStats] = useState({
    totalOrders: 0,
    totalProducts: 0,
    totalOptimizations: 0,
    totalCuttingPlans: 0,
  })
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchStats()
  }, [])

  const fetchStats = async () => {
    try {
      const response = await dashboardAPI.getStats()
      setStats({
        totalOrders: response.data.total_orders || 0,
        totalProducts: response.data.total_products || 0,
        totalOptimizations: response.data.total_optimizations || 0,
        totalCuttingPlans: response.data.total_cutting_plans || 0,
      })
      setLoading(false)
    } catch (error) {
      console.error('Dashboard stats yüklenemedi:', error)
      // Fallback to default values
      setStats({
        totalOrders: 0,
        totalProducts: 0,
        totalOptimizations: 0,
        totalCuttingPlans: 0,
      })
      setLoading(false)
    }
  }

  const statCards = [
    {
      name: 'Toplam Sipariş',
      value: stats.totalOrders,
      icon: ShoppingCartIcon,
      color: 'bg-blue-500',
      href: '/orders',
    },
    {
      name: 'Toplam Ürün',
      value: stats.totalProducts.toLocaleString('tr-TR'),
      icon: CubeIcon,
      color: 'bg-green-500',
      href: '/products',
    },
    {
      name: 'Optimizasyon',
      value: stats.totalOptimizations,
      icon: SparklesIcon,
      color: 'bg-purple-500',
      href: '/optimization',
    },
    {
      name: 'Kesim Planı',
      value: stats.totalCuttingPlans,
      icon: ChartBarIcon,
      color: 'bg-orange-500',
      href: '/cutting-plans',
    },
  ]

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Dashboard</h1>

      {/* Stats Grid */}
      <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-4 gap-6 mb-8">
        {statCards.map((stat) => (
          <Link
            key={stat.name}
            to={stat.href}
            className="card hover:shadow-lg transition-shadow cursor-pointer"
          >
            <div className="flex items-center">
              <div className={`${stat.color} p-3 rounded-lg`}>
                <stat.icon className="h-6 w-6 text-white" />
              </div>
              <div className="ml-4">
                <p className="text-sm font-medium text-gray-600">{stat.name}</p>
                <p className="text-2xl font-bold text-gray-900">{stat.value}</p>
              </div>
            </div>
          </Link>
        ))}
      </div>

      {/* Quick Actions */}
      <div className="card mb-8">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Hızlı İşlemler</h2>
        <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
          <Link
            to="/orders/upload"
            className="btn-primary text-center"
          >
            Yeni Sipariş Yükle
          </Link>
          <Link
            to="/optimization"
            className="btn-primary text-center"
          >
            Optimizasyon Çalıştır
          </Link>
          <Link
            to="/reports"
            className="btn-primary text-center"
          >
            Raporları Görüntüle
          </Link>
        </div>
      </div>

      {/* Recent Activity */}
      <div className="card">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Son Aktiviteler</h2>
        <p className="text-gray-600">Henüz aktivite bulunmamaktadır.</p>
      </div>
    </div>
  )
}

