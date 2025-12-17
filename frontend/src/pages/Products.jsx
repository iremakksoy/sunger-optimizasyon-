import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { productsAPI } from '../utils/api'
import { MagnifyingGlassIcon, TrashIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

export default function Products() {
  const [products, setProducts] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [page, setPage] = useState(1)
  const [totalCount, setTotalCount] = useState(0)
  const itemsPerPage = 20

  useEffect(() => {
    fetchProducts()
  }, [page])

  useEffect(() => {
    // Arama değiştiğinde ilk sayfaya dön
    if (searchTerm !== '') {
      setPage(1)
    }
  }, [searchTerm])

  const fetchProducts = async () => {
    try {
      setLoading(true)
      const params = {
        limit: itemsPerPage,
        offset: (page - 1) * itemsPerPage
      }
      
      if (searchTerm) {
        params.search = searchTerm
      }
      
      const response = await productsAPI.getAll(params)
      const productsData = response.data || []
      setProducts(productsData)
      
      // Toplam sayıyı al (sadece ilk yüklemede veya arama yapıldığında)
      if (totalCount === 0 || searchTerm) {
        try {
          const countResponse = await productsAPI.getCount(searchTerm || undefined)
          setTotalCount(countResponse.data.count || 0)
        } catch (e) {
          console.error('Toplam sayı alınamadı:', e)
          // Varsayılan değer
          if (totalCount === 0) {
            setTotalCount(34609)
          }
        }
      }
      
      setLoading(false)
    } catch (error) {
      console.error('Ürünler yüklenemedi:', error)
      toast.error('Ürünler yüklenirken hata oluştu')
      setProducts([])
      setLoading(false)
    }
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    setPage(1)
    setTotalCount(0) // Toplam sayıyı yeniden al
    await fetchProducts()
  }

  const handleDeleteAll = async () => {
    // İlk onay
    const firstConfirm = window.confirm(
      `TÜM ÜRÜN KATALOĞUNU SİLMEK İSTEDİĞİNİZDEN EMİN MİSİNİZ?\n\n` +
      `Bu işlem ${totalCount.toLocaleString('tr-TR')} ürünü kalıcı olarak silecektir.\n` +
      `Bu işlem GERİ ALINAMAZ!\n\n` +
      `Devam etmek için "Tamam" yazın:`
    )

    if (!firstConfirm) {
      toast.error('İşlem iptal edildi')
      return
    }

    // İkinci onay (kullanıcı "Tamam" yazmalı)
    const userInput = window.prompt(
      `SON UYARI: Bu işlem ${totalCount.toLocaleString('tr-TR')} ürünü kalıcı olarak silecek!\n\n` +
      `Devam etmek için "SİL" yazın:`
    )

    if (userInput !== 'SİL') {
      toast.error('İşlem iptal edildi')
      return
    }

    try {
      const response = await productsAPI.deleteAll()
      toast.success(response.data.message || 'Tüm ürün kataloğu silindi')
      setTotalCount(0)
      setPage(1)
      await fetchProducts()
    } catch (error) {
      console.error('Tüm ürün silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Ürünler silinirken hata oluştu')
    }
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Ürün Kataloğu</h1>
        <div className="flex gap-2">
          <Link to="/products/upload" className="btn-primary">
            Ürün Yükle
          </Link>
          {totalCount > 0 && (
            <button
              onClick={handleDeleteAll}
              className="btn-danger flex items-center gap-2"
              title="Tüm ürün kataloğunu sil (Dikkatli kullanın!)"
            >
              <TrashIcon className="h-5 w-5" />
              Tümünü Sil
            </button>
          )}
        </div>
      </div>

      {/* Search */}
      <div className="card mb-6">
        <form onSubmit={handleSearch}>
          <div className="flex gap-2">
            <div className="flex-1 relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Ürün kodu veya adı ile ara..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="input-field pl-10"
              />
            </div>
            <button type="submit" className="btn-primary">
              Ara
            </button>
          </div>
        </form>
      </div>

      {/* Products Info */}
      <div className="card mb-6">
        <p className="text-gray-600">
          Toplam <span className="font-bold text-gray-900">{totalCount.toLocaleString('tr-TR')}</span> ürün bulunmaktadır.
          {searchTerm && (
            <span className="ml-2">
              (<span className="font-semibold">{products.length}</span> sonuç gösteriliyor)
            </span>
          )}
        </p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : products.length === 0 ? (
        <div className="card">
          <p className="text-gray-600 text-center py-8">
            {searchTerm ? 'Arama sonucu bulunamadı' : 'Henüz ürün bulunmamaktadır'}
          </p>
        </div>
      ) : (
        <>
          {/* Products Table */}
          <div className="card">
            <div className="table-container">
              <table className="table">
                <thead className="table-head">
                  <tr>
                    <th className="table-header">Stok Kodu</th>
                    <th className="table-header">Stok Adı</th>
                    <th className="table-header">DNS</th>
                    <th className="table-header">En</th>
                    <th className="table-header">Boy</th>
                    <th className="table-header">Yükseklik</th>
                    <th className="table-header">Birim</th>
                  </tr>
                </thead>
                <tbody className="table-body">
                  {products.map((product) => (
                    <tr key={product.id} className="table-row">
                      <td className="table-cell font-medium">{product.stock_code || '-'}</td>
                      <td className="table-cell">{product.stock_name || '-'}</td>
                      <td className="table-cell">{product.dns || '-'}</td>
                      <td className="table-cell">{product.width || 0}</td>
                      <td className="table-cell">{product.length || 0}</td>
                      <td className="table-cell">{product.height || 0}</td>
                      <td className="table-cell">{product.unit || '-'}</td>
                    </tr>
                  ))}
                </tbody>
              </table>
            </div>
          </div>

          {/* Pagination */}
          <div className="flex justify-between items-center mt-6">
            <button
              onClick={() => setPage(Math.max(1, page - 1))}
              disabled={page === 1}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Önceki
            </button>
            <span className="text-gray-600">
              Sayfa {page} / {Math.ceil(totalCount / itemsPerPage) || 1}
            </span>
            <button
              onClick={() => setPage(page + 1)}
              disabled={products.length < itemsPerPage}
              className="btn-secondary disabled:opacity-50 disabled:cursor-not-allowed"
            >
              Sonraki
            </button>
          </div>
        </>
      )}
    </div>
  )
}
