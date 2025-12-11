import { Link, useLocation, useNavigate } from 'react-router-dom'
import { 
  HomeIcon, 
  ShoppingCartIcon, 
  CubeIcon,
  ArchiveBoxIcon,
  SparklesIcon, 
  DocumentTextIcon, 
  ChartBarIcon,
  ArrowUpTrayIcon,
  ArrowRightOnRectangleIcon
} from '@heroicons/react/24/outline'
import { useAuth } from '../contexts/AuthContext'
import toast from 'react-hot-toast'

const navigation = [
  { name: 'Dashboard', href: '/dashboard', icon: HomeIcon },
  { name: 'Siparişler', href: '/orders', icon: ShoppingCartIcon },
  { name: 'Sipariş Yükle', href: '/orders/upload', icon: ArrowUpTrayIcon },
  { name: 'Ürünler', href: '/products', icon: CubeIcon },
  { name: 'Ürün Yükle', href: '/products/upload', icon: ArrowUpTrayIcon },
  { name: 'Stok', href: '/stock', icon: ArchiveBoxIcon },
  { name: 'Stok Yükle', href: '/stock/upload', icon: ArrowUpTrayIcon },
  { name: 'Excel Geçmişi', href: '/upload-history', icon: DocumentTextIcon },
  { name: 'Optimizasyon', href: '/optimization', icon: SparklesIcon },
  { name: 'Kesim Planları', href: '/cutting-plans', icon: DocumentTextIcon },
  { name: 'Raporlar', href: '/reports', icon: ChartBarIcon },
]

export default function Layout({ children }) {
  const location = useLocation()
  const navigate = useNavigate()
  const { user, logout } = useAuth()

  const handleLogout = () => {
    logout()
    toast.success('Çıkış yapıldı')
    navigate('/login')
  }

  return (
    <div className="min-h-screen bg-gray-50">
      {/* Sidebar */}
      <div className="fixed inset-y-0 left-0 w-64 bg-gray-900 text-white">
        <div className="flex flex-col h-full">
          {/* Logo */}
          <div className="flex items-center justify-center h-16 bg-gray-800">
            <h1 className="text-xl font-bold">Sünger Optimizasyon</h1>
          </div>

          {/* User Info */}
          {user && (
            <div className="px-4 py-3 border-b border-gray-800">
              <div className="flex items-center">
                {user.picture_url ? (
                  <img
                    src={user.picture_url}
                    alt={user.name}
                    className="w-8 h-8 rounded-full mr-2"
                  />
                ) : (
                  <div className="w-8 h-8 rounded-full bg-primary-600 flex items-center justify-center mr-2">
                    <span className="text-sm font-semibold">
                      {user.name?.charAt(0).toUpperCase() || 'U'}
                    </span>
                  </div>
                )}
                <div className="flex-1 min-w-0">
                  <p className="text-sm font-medium truncate">{user.name}</p>
                  <p className="text-xs text-gray-400 truncate">{user.email}</p>
                </div>
              </div>
            </div>
          )}

          {/* Navigation */}
          <nav className="flex-1 px-4 py-6 space-y-2 overflow-y-auto">
            {navigation.map((item) => {
              const isActive = location.pathname === item.href
              return (
                <Link
                  key={item.name}
                  to={item.href}
                  className={`flex items-center px-4 py-3 rounded-lg transition-colors ${
                    isActive
                      ? 'bg-primary-600 text-white'
                      : 'text-gray-300 hover:bg-gray-800 hover:text-white'
                  }`}
                >
                  <item.icon className="h-5 w-5 mr-3" />
                  <span className="font-medium">{item.name}</span>
                </Link>
              )
            })}
          </nav>

          {/* Footer */}
          <div className="p-4 border-t border-gray-800 space-y-2">
            <button
              onClick={handleLogout}
              className="w-full flex items-center px-4 py-2 rounded-lg text-gray-300 hover:bg-gray-800 hover:text-white transition-colors"
            >
              <ArrowRightOnRectangleIcon className="h-5 w-5 mr-3" />
              <span className="font-medium">Çıkış Yap</span>
            </button>
            <p className="text-sm text-gray-400 text-center">
              © 2025 Sünger Optimizasyon
            </p>
          </div>
        </div>
      </div>

      {/* Main Content */}
      <div className="pl-64">
        <main className="p-8">
          {children}
        </main>
      </div>
    </div>
  )
}

