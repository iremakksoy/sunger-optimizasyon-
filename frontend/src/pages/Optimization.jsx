import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { optimizationAPI, ordersAPI } from '../utils/api'
import { SparklesIcon, CheckIcon } from '@heroicons/react/24/outline'

export default function Optimization() {
  const [selectedOrders, setSelectedOrders] = useState([])
  const [orders, setOrders] = useState([])
  const [loadingOrders, setLoadingOrders] = useState(true)
  const [sessionName, setSessionName] = useState('')
  const [loading, setLoading] = useState(false)
  const navigate = useNavigate()

  useEffect(() => {
    fetchOrders()
  }, [])

  const fetchOrders = async () => {
    try {
      setLoadingOrders(true)
      const response = await ordersAPI.getAll()
      setOrders(response.data || [])
    } catch (error) {
      console.error('Siparişler yüklenemedi:', error)
      toast.error('Siparişler yüklenirken hata oluştu')
    } finally {
      setLoadingOrders(false)
    }
  }

  const toggleOrderSelection = (orderId) => {
    setSelectedOrders(prev => 
      prev.includes(orderId)
        ? prev.filter(id => id !== orderId)
        : [...prev, orderId]
    )
  }

  const handleSelectAll = () => {
    if (selectedOrders.length === orders.length) {
      setSelectedOrders([])
    } else {
      setSelectedOrders(orders.map(o => o.id))
    }
  }

  const handleRunOptimization = async () => {
    if (selectedOrders.length === 0) {
      toast.error('Lütfen en az bir sipariş seçin')
      return
    }

    if (!sessionName.trim()) {
      // Otomatik oturum adı oluştur
      const date = new Date().toLocaleDateString('tr-TR')
      setSessionName(`Optimizasyon - ${date}`)
    }

    setLoading(true)
    try {
      const response = await optimizationAPI.create({
        session_name: sessionName || `Optimizasyon - ${new Date().toLocaleDateString('tr-TR')}`,
        order_ids: selectedOrders,
        optimization_type: 'minimize_waste'
      })
      
      toast.success('Optimizasyon başlatıldı! Arka planda çalışıyor...')
      navigate(`/cutting-plans?session_id=${response.data.id}`)
    } catch (error) {
      console.error('Optimizasyon hatası:', error)
      const errorMsg = error.response?.data?.detail || 'Optimizasyon başlatılamadı'
      toast.error(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  const selectedOrdersData = orders.filter(o => selectedOrders.includes(o.id))

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Optimizasyon</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Optimization Settings */}
        <div className="lg:col-span-2">
          <div className="card mb-6">
            <div className="flex items-center mb-6">
              <SparklesIcon className="h-8 w-8 text-primary-600 mr-3" />
              <h2 className="text-xl font-bold text-gray-900">Optimizasyon Ayarları</h2>
            </div>

            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Oturum Adı
                </label>
                <input
                  type="text"
                  value={sessionName}
                  onChange={(e) => setSessionName(e.target.value)}
                  placeholder={`Optimizasyon - ${new Date().toLocaleDateString('tr-TR')}`}
                  className="input-field"
                />
              </div>

              <div className="pt-4 border-t">
                <button
                  onClick={handleRunOptimization}
                  disabled={loading || selectedOrders.length === 0}
                  className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {loading ? 'Optimizasyon Çalıştırılıyor...' : 'Optimizasyonu Başlat'}
                </button>
              </div>
            </div>
          </div>

          {/* Order Selection */}
          <div className="card">
            <div className="flex justify-between items-center mb-4">
              <h2 className="text-xl font-bold text-gray-900">Sipariş Seçimi</h2>
              <button
                onClick={handleSelectAll}
                className="text-sm text-primary-600 hover:text-primary-700"
              >
                {selectedOrders.length === orders.length ? 'Tümünü Kaldır' : 'Tümünü Seç'}
              </button>
            </div>

            {loadingOrders ? (
              <div className="flex items-center justify-center py-8">
                <div className="animate-spin rounded-full h-8 w-8 border-b-2 border-primary-600"></div>
              </div>
            ) : (
              <div className="space-y-2 max-h-96 overflow-y-auto">
                {orders.length === 0 ? (
                  <p className="text-gray-600 text-center py-8">
                    Henüz sipariş bulunmamaktadır. Önce sipariş yükleyin.
                  </p>
                ) : (
                  orders.map((order) => {
                    const isSelected = selectedOrders.includes(order.id)
                    return (
                      <div
                        key={order.id}
                        onClick={() => toggleOrderSelection(order.id)}
                        className={`p-4 border rounded-lg cursor-pointer transition-colors ${
                          isSelected
                            ? 'border-primary-500 bg-primary-50'
                            : 'border-gray-300 hover:border-primary-300'
                        }`}
                      >
                        <div className="flex items-center justify-between">
                          <div className="flex-1">
                            <div className="flex items-center gap-2">
                              <div
                                className={`w-5 h-5 rounded border-2 flex items-center justify-center ${
                                  isSelected
                                    ? 'bg-primary-600 border-primary-600'
                                    : 'border-gray-300'
                                }`}
                              >
                                {isSelected && (
                                  <CheckIcon className="w-4 h-4 text-white" />
                                )}
                              </div>
                              <span className="font-medium text-gray-900">
                                {order.order_no || `Sipariş #${order.id}`}
                              </span>
                            </div>
                            {order.customer_name && (
                              <p className="text-sm text-gray-600 ml-7 mt-1">
                                {order.customer_name}
                              </p>
                            )}
                            {order.order_date && (
                              <p className="text-xs text-gray-500 ml-7 mt-1">
                                {new Date(order.order_date).toLocaleDateString('tr-TR')}
                              </p>
                            )}
                          </div>
                          {order.item_count !== undefined && (
                            <span className="text-sm text-gray-600">
                              {order.item_count} kalem
                            </span>
                          )}
                        </div>
                      </div>
                    )
                  })
                )}
              </div>
            )}

            {selectedOrders.length > 0 && (
              <div className="mt-4 p-4 bg-primary-50 rounded-lg">
                <p className="text-sm font-medium text-primary-900">
                  {selectedOrders.length} sipariş seçildi
                </p>
                <p className="text-xs text-primary-700 mt-1">
                  Toplam {selectedOrdersData.reduce((sum, o) => sum + (o.item_count || 0), 0)} kalem optimizasyona dahil edilecek
                </p>
              </div>
            )}
          </div>
        </div>

        {/* Info */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Bilgilendirme</h2>
            <div className="space-y-3 text-sm text-gray-600">
              <p>
                <strong>Optimizasyon Nedir?</strong>
                <br />
                Seçilen siparişler için en az fire ile kesim planları oluşturur.
              </p>
              <p>
                <strong>Tolerans:</strong>
                <br />
                Her sipariş için %5-%10 tolerans ayarlanmıştır. Bu tolerans eksik/fazla teslimat için kullanılır.
              </p>
              <p>
                <strong>Algoritma:</strong>
                <br />
                Rectangle Packing algoritması kullanılır. Ürünler kaynak bloklar üzerine en verimli şekilde yerleştirilir.
              </p>
              <p>
                <strong>Sonuç:</strong>
                <br />
                Optimizasyon tamamlandıktan sonra kesim planları ve raporlar görüntülenebilir.
              </p>
            </div>
          </div>
        </div>
      </div>
    </div>
  )
}
