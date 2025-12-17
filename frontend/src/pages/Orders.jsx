import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { format } from 'date-fns'
import { tr } from 'date-fns/locale'
import { ordersAPI } from '../utils/api'
import { EyeIcon, TrashIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

export default function Orders() {
  const [orders, setOrders] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [selectedOrders, setSelectedOrders] = useState(new Set())

  useEffect(() => {
    fetchOrders()
  }, [])

  const fetchOrders = async () => {
    try {
      const response = await ordersAPI.getAll()
      const ordersData = response.data.map(order => ({
        id: order.id,
        order_no: order.order_no,
        order_ref_code: order.order_ref_code,
        customer_name: order.customer_name,
        order_date: order.order_date,
        delivery_date: order.delivery_date,
        status: order.status,
        item_count: order.item_count || 0,
      }))
      setOrders(ordersData)
      setLoading(false)
    } catch (error) {
      console.error('Siparişler yüklenemedi:', error)
      setOrders([])
      setLoading(false)
    }
  }

  const filteredOrders = orders.filter(order =>
    order.order_no.toLowerCase().includes(searchTerm.toLowerCase()) ||
    order.customer_name.toLowerCase().includes(searchTerm.toLowerCase())
  )

  const handleSelectAll = (e) => {
    if (e.target.checked) {
      const allIds = new Set(filteredOrders.map(order => order.id))
      setSelectedOrders(allIds)
    } else {
      setSelectedOrders(new Set())
    }
  }

  const handleSelectOrder = (orderId) => {
    const newSelected = new Set(selectedOrders)
    if (newSelected.has(orderId)) {
      newSelected.delete(orderId)
    } else {
      newSelected.add(orderId)
    }
    setSelectedOrders(newSelected)
  }

  const handleDeleteOrder = async (orderId) => {
    if (!confirm('Bu siparişi silmek istediğinize emin misiniz? Sipariş kalemleri de silinecektir.')) {
      return
    }

    try {
      await ordersAPI.delete(orderId)
      toast.success('Sipariş silindi')
      setSelectedOrders(new Set())
      await fetchOrders()
    } catch (error) {
      console.error('Sipariş silinemedi:', error)
      toast.error('Sipariş silinirken hata oluştu')
    }
  }

  const handleBulkDelete = async () => {
    if (selectedOrders.size === 0) {
      toast.error('Lütfen silmek için sipariş seçin')
      return
    }

    if (!confirm(`${selectedOrders.size} adet siparişi silmek istediğinize emin misiniz? Tüm sipariş kalemleri de silinecektir.`)) {
      return
    }

    try {
      const orderIds = Array.from(selectedOrders)
      const response = await ordersAPI.bulkDelete(orderIds)
      toast.success(response.data.message || `${selectedOrders.size} adet sipariş silindi`)
      setSelectedOrders(new Set())
      await fetchOrders()
    } catch (error) {
      console.error('Toplu sipariş silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Siparişler silinirken hata oluştu')
    }
  }

  const handleDeleteAllOrders = async () => {
    if (!confirm('TÜM SİPARİŞLERİ SİLMEK İSTEDİĞİNİZE EMİN MİSİNİZ?\n\nBu işlem geri alınamaz! Tüm siparişler ve sipariş kalemleri kalıcı olarak silinecektir.')) {
      return
    }
    
    if (!confirm('SON KONTROL: Tüm siparişleri silmek istediğinize kesinlikle emin misiniz?')) {
      return
    }

    try {
      const response = await ordersAPI.deleteAll()
      toast.success(response.data.message || 'Tüm siparişler silindi')
      setSelectedOrders(new Set())
      await fetchOrders()
    } catch (error) {
      console.error('Tüm siparişleri silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Siparişler silinirken hata oluştu')
    }
  }

  if (loading) {
    return (
      <div className="flex items-center justify-center h-64">
        <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
      </div>
    )
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Siparişler</h1>
        <div className="flex gap-2">
          <Link to="/orders/upload" className="btn-primary">
            Yeni Sipariş Yükle
          </Link>
          {selectedOrders.size > 0 && (
            <button
              onClick={handleBulkDelete}
              className="btn-danger flex items-center gap-2"
            >
              <TrashIcon className="h-5 w-5" />
              Seçilenleri Sil ({selectedOrders.size})
            </button>
          )}
          {orders.length > 0 && (
            <button
              onClick={handleDeleteAllOrders}
              className="btn-danger text-sm flex items-center gap-2"
            >
              <TrashIcon className="h-4 w-4" />
              Tüm Siparişleri Sil
            </button>
          )}
        </div>
      </div>

      {/* Search */}
      <div className="card mb-6">
        <div className="flex gap-4 items-center">
          <input
            type="text"
            placeholder="Sipariş no veya müşteri adı ile ara..."
            value={searchTerm}
            onChange={(e) => setSearchTerm(e.target.value)}
            className="input-field flex-1"
          />
          {filteredOrders.length > 0 && (
            <div className="flex items-center gap-2">
              {selectedOrders.size > 0 && (
                <span className="text-sm text-gray-600">
                  {selectedOrders.size} adet seçili
                </span>
              )}
              <button
                onClick={(e) => {
                  const allChecked = filteredOrders.length > 0 && selectedOrders.size === filteredOrders.length
                  if (allChecked) {
                    setSelectedOrders(new Set())
                  } else {
                    const allIds = new Set(filteredOrders.map(order => order.id))
                    setSelectedOrders(allIds)
                  }
                }}
                className="btn-secondary text-sm"
              >
                {filteredOrders.length > 0 && selectedOrders.size === filteredOrders.length ? 'Seçimi Kaldır' : 'Tümünü Seç'}
              </button>
            </div>
          )}
        </div>
      </div>

      {/* Orders Table */}
      <div className="card">
        <div className="table-container">
          <table className="table">
            <thead className="table-head">
              <tr>
                <th className="table-header w-12">
                  <div className="flex items-center gap-2">
                    <input
                      type="checkbox"
                      checked={filteredOrders.length > 0 && selectedOrders.size === filteredOrders.length}
                      onChange={handleSelectAll}
                      className="rounded"
                      title={filteredOrders.length > 0 && selectedOrders.size === filteredOrders.length ? "Tümünü Kaldır" : "Tümünü Seç"}
                    />
                    <span className="text-xs text-gray-500">
                      {selectedOrders.size > 0 && `(${selectedOrders.size})`}
                    </span>
                  </div>
                </th>
                <th className="table-header">Sipariş No</th>
                <th className="table-header">Müşteri</th>
                <th className="table-header">Sipariş Tarihi</th>
                <th className="table-header">Teslim Tarihi</th>
                <th className="table-header">Kalem Sayısı</th>
                <th className="table-header">Durum</th>
                <th className="table-header">İşlemler</th>
              </tr>
            </thead>
            <tbody className="table-body">
              {filteredOrders.length === 0 ? (
                <tr>
                  <td colSpan="8" className="table-cell text-center text-gray-500 py-8">
                    {searchTerm ? 'Arama sonucu bulunamadı' : 'Henüz sipariş bulunmamaktadır'}
                  </td>
                </tr>
              ) : (
                filteredOrders.map((order) => (
                  <tr key={order.id} className="table-row">
                    <td className="table-cell">
                      <input
                        type="checkbox"
                        checked={selectedOrders.has(order.id)}
                        onChange={() => handleSelectOrder(order.id)}
                        className="rounded"
                      />
                    </td>
                    <td className="table-cell font-medium">{order.order_no}</td>
                    <td className="table-cell">{order.customer_name}</td>
                    <td className="table-cell">
                      {format(new Date(order.order_date), 'dd.MM.yyyy', { locale: tr })}
                    </td>
                    <td className="table-cell">
                      {format(new Date(order.delivery_date), 'dd.MM.yyyy', { locale: tr })}
                    </td>
                    <td className="table-cell">{order.item_count}</td>
                    <td className="table-cell">
                      <span
                        className={`px-2 py-1 text-xs font-semibold rounded-full ${
                          order.status === 'pending'
                            ? 'bg-yellow-100 text-yellow-800'
                            : order.status === 'completed'
                            ? 'bg-green-100 text-green-800'
                            : 'bg-gray-100 text-gray-800'
                        }`}
                      >
                        {order.status === 'pending'
                          ? 'Bekliyor'
                          : order.status === 'completed'
                          ? 'Tamamlandı'
                          : 'İşleniyor'}
                      </span>
                    </td>
                    <td className="table-cell">
                      <div className="flex items-center gap-3">
                        <Link
                          to={`/orders/${order.id}`}
                          className="text-primary-600 hover:text-primary-700"
                          title="Detay"
                        >
                          <EyeIcon className="h-5 w-5" />
                        </Link>
                        <button
                          onClick={() => handleDeleteOrder(order.id)}
                          className="text-red-600 hover:text-red-700"
                          title="Sil"
                        >
                          <TrashIcon className="h-5 w-5" />
                        </button>
                      </div>
                    </td>
                  </tr>
                ))
              )}
            </tbody>
          </table>
        </div>
      </div>
    </div>
  )
}

