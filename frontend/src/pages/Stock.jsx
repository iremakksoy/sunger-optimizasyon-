import { useEffect, useState } from 'react'
import { Link } from 'react-router-dom'
import { stockAPI, productsAPI } from '../utils/api'
import { MagnifyingGlassIcon, PlusIcon, TrashIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

export default function Stock() {
  const [stock, setStock] = useState([])
  const [loading, setLoading] = useState(true)
  const [searchTerm, setSearchTerm] = useState('')
  const [stockType, setStockType] = useState('') // '' = all, 'original', 'remainder'
  const [status, setStatus] = useState('available') // 'available', 'all'
  const [page, setPage] = useState(1)
  const [totalCount, setTotalCount] = useState(0)
  const [showAddForm, setShowAddForm] = useState(false)
  const [addMode, setAddMode] = useState('manual') // 'manual' veya 'product'
  const [selectedProduct, setSelectedProduct] = useState(null)
  const [addQuantity, setAddQuantity] = useState(1)
  const [searchProductTerm, setSearchProductTerm] = useState('')
  const [productSearchResults, setProductSearchResults] = useState([])
  // Manuel ekleme için
  const [manualWidth, setManualWidth] = useState('')
  const [manualLength, setManualLength] = useState('')
  const [manualHeight, setManualHeight] = useState('0')
  const [manualStockCode, setManualStockCode] = useState('')
  const [manualNotes, setManualNotes] = useState('')
  const [selectedStocks, setSelectedStocks] = useState(new Set())
  const itemsPerPage = 20

  useEffect(() => {
    fetchStock()
  }, [page, stockType, status])

  useEffect(() => {
    if (searchTerm !== '') {
      setPage(1)
    }
  }, [searchTerm])

  const fetchStock = async () => {
    try {
      setLoading(true)
      const params = {
        limit: itemsPerPage,
        offset: (page - 1) * itemsPerPage
      }
      
      if (searchTerm) {
        params.search = searchTerm
      }
      
      if (stockType) {
        params.stock_type = stockType
      }
      
      if (status && status !== 'all') {
        params.status = status
      }
      
      const response = await stockAPI.getAll(params)
      const stockData = response.data || []
      setStock(stockData)
      
      if (totalCount === 0 || searchTerm || stockType || status) {
        try {
          const countResponse = await stockAPI.getCount({
            search: searchTerm || undefined,
            stock_type: stockType || undefined,
            status: status !== 'all' ? status : undefined
          })
          setTotalCount(countResponse.data.count || 0)
        } catch (e) {
          console.error('Toplam sayı alınamadı:', e)
        }
      }
      
      setLoading(false)
    } catch (error) {
      console.error('Stok yüklenemedi:', error)
      toast.error('Stok yüklenirken hata oluştu')
      setStock([])
      setLoading(false)
    }
  }

  const handleSearch = async (e) => {
    e.preventDefault()
    setPage(1)
    setTotalCount(0)
    await fetchStock()
  }

  const searchProducts = async (term) => {
    if (!term || term.length < 2) {
      setProductSearchResults([])
      return
    }
    
    try {
      const response = await productsAPI.search(term)
      setProductSearchResults(response.data || [])
    } catch (error) {
      console.error('Ürün arama hatası:', error)
      setProductSearchResults([])
    }
  }

  const handleAddStock = async () => {
    if (addMode === 'product') {
      // Ürün kodu ile ekleme
      if (!selectedProduct) {
        toast.error('Lütfen bir ürün seçin')
        return
      }
      
      if (addQuantity < 1) {
        toast.error('Miktar en az 1 olmalıdır')
        return
      }

      try {
        await stockAPI.create({
          product_id: selectedProduct.id,
          quantity: addQuantity
        })
        toast.success(`${addQuantity} adet stok eklendi`)
        resetForm()
        await fetchStock()
      } catch (error) {
        console.error('Stok eklenemedi:', error)
        const errorMsg = error.response?.data?.detail || 'Stok eklenirken hata oluştu'
        toast.error(errorMsg)
      }
    } else {
      // Manuel boyutlarla ekleme
      if (!manualWidth || !manualLength) {
        toast.error('En ve Boy zorunludur')
        return
      }
      
      const width = parseFloat(manualWidth)
      const length = parseFloat(manualLength)
      const height = parseFloat(manualHeight) || 0
      
      if (isNaN(width) || width <= 0) {
        toast.error('En geçerli bir sayı olmalıdır')
        return
      }
      
      if (isNaN(length) || length <= 0) {
        toast.error('Boy geçerli bir sayı olmalıdır')
        return
      }
      
      if (addQuantity < 1) {
        toast.error('Miktar en az 1 olmalıdır')
        return
      }

      try {
        await stockAPI.create({
          width: width,
          length: length,
          height: height,
          quantity: addQuantity,
          stock_code: manualStockCode || undefined,
          notes: manualNotes || undefined
        })
        toast.success(`${addQuantity} adet ham sünger stoku eklendi`)
        resetForm()
        await fetchStock()
      } catch (error) {
        console.error('Stok eklenemedi:', error)
        const errorMsg = error.response?.data?.detail || 'Stok eklenirken hata oluştu'
        toast.error(errorMsg)
      }
    }
  }
  
  const resetForm = () => {
    setShowAddForm(false)
    setAddMode('manual')
    setSelectedProduct(null)
    setAddQuantity(1)
    setSearchProductTerm('')
    setProductSearchResults([])
    setManualWidth('')
    setManualLength('')
    setManualHeight('0')
    setManualStockCode('')
    setManualNotes('')
  }

  const handleDeleteStock = async (stockId) => {
    if (!confirm('Bu stok kaydını silmek istediğinize emin misiniz?')) {
      return
    }

    try {
      await stockAPI.delete(stockId)
      toast.success('Stok silindi')
      setSelectedStocks(new Set())
      await fetchStock()
    } catch (error) {
      console.error('Stok silinemedi:', error)
      toast.error('Stok silinirken hata oluştu')
    }
  }

  const handleSelectAll = (e) => {
    if (e.target.checked) {
      const allIds = new Set(stock.map(item => item.id))
      setSelectedStocks(allIds)
    } else {
      setSelectedStocks(new Set())
    }
  }

  const handleSelectAllStock = async () => {
    try {
      // Mevcut filtreleri kullanarak tüm stok ID'lerini getir
      const params = {}
      if (stockType) params.stock_type = stockType
      if (status && status !== 'all') params.status = status
      if (searchTerm) params.search = searchTerm
      
      const response = await stockAPI.getAllIds(params)
      const allIds = response.data.ids || []
      setSelectedStocks(new Set(allIds))
      toast.success(`${allIds.length} adet stok seçildi`)
    } catch (error) {
      console.error('Tüm stoklar seçilemedi:', error)
      toast.error('Tüm stoklar seçilirken hata oluştu')
    }
  }

  const handleSelectStock = (stockId) => {
    const newSelected = new Set(selectedStocks)
    if (newSelected.has(stockId)) {
      newSelected.delete(stockId)
    } else {
      newSelected.add(stockId)
    }
    setSelectedStocks(newSelected)
  }

  const handleBulkDelete = async () => {
    if (selectedStocks.size === 0) {
      toast.error('Lütfen silmek için stok seçin')
      return
    }

    if (!confirm(`${selectedStocks.size} adet stok kaydını silmek istediğinize emin misiniz?`)) {
      return
    }

    try {
      const stockIds = Array.from(selectedStocks)
      const response = await stockAPI.bulkDelete(stockIds)
      toast.success(response.data.message || `${selectedStocks.size} adet stok silindi`)
      setSelectedStocks(new Set())
      await fetchStock()
    } catch (error) {
      console.error('Toplu stok silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Stoklar silinirken hata oluştu')
    }
  }

  const handleDeleteAll = async () => {
    if (!confirm(
      `⚠️ DİKKAT! ⚠️\n\n` +
      `TÜM STOK KAYITLARINI SİLMEK ÜZERESİNİZ!\n\n` +
      `Toplam ${totalCount.toLocaleString('tr-TR')} adet stok kaydı silinecek.\n` +
      `Bu işlem GERİ ALINAMAZ!\n\n` +
      `Devam etmek istediğinize emin misiniz?`
    )) {
      return
    }

    // İkinci onay - kullanıcıdan "OK" yazmasını iste
    const userInput = prompt(
      `Son Onay:\n\n` +
      `TÜM STOK KAYITLARINI SİLMEK için "OK" yazın:\n\n` +
      `(Tüm stok kayıtları kalıcı olarak silinecek!)`
    )

    if (userInput !== 'OK') {
      toast.error('İşlem iptal edildi')
      return
    }

    try {
      const response = await stockAPI.deleteAll()
      toast.success(response.data.message || 'Tüm stok kayıtları silindi')
      setSelectedStocks(new Set())
      await fetchStock()
    } catch (error) {
      console.error('Tüm stok silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Stoklar silinirken hata oluştu')
    }
  }

  const getStockTypeBadge = (type) => {
    if (type === 'original') {
      return <span className="px-2 py-1 text-xs font-semibold rounded bg-blue-100 text-blue-800">Ham Blok</span>
    } else if (type === 'remainder') {
      return <span className="px-2 py-1 text-xs font-semibold rounded bg-yellow-100 text-yellow-800">Kalan Parça</span>
    }
    return null
  }

  const getStatusBadge = (status) => {
    const badges = {
      'available': <span className="px-2 py-1 text-xs font-semibold rounded bg-green-100 text-green-800">Kullanılabilir</span>,
      'reserved': <span className="px-2 py-1 text-xs font-semibold rounded bg-yellow-100 text-yellow-800">Rezerve</span>,
      'used': <span className="px-2 py-1 text-xs font-semibold rounded bg-gray-100 text-gray-800">Kullanıldı</span>,
      'discarded': <span className="px-2 py-1 text-xs font-semibold rounded bg-red-100 text-red-800">İptal</span>
    }
    return badges[status] || null
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Stok Yönetimi</h1>
        <div className="flex gap-2">
          <button
            onClick={() => setShowAddForm(!showAddForm)}
            className="btn-primary flex items-center gap-2"
          >
            <PlusIcon className="h-5 w-5" />
            Stok Ekle
          </button>
          <Link to="/stock/upload" className="btn-primary">
            Excel Yükle
          </Link>
          {selectedStocks.size > 0 && (
            <button
              onClick={handleBulkDelete}
              className="btn-danger flex items-center gap-2"
            >
              <TrashIcon className="h-5 w-5" />
              Seçilenleri Sil ({selectedStocks.size})
            </button>
          )}
          {totalCount > 0 && (
            <button
              onClick={handleDeleteAll}
              className="btn-danger flex items-center gap-2"
              title="Tüm stok kayıtlarını sil (Dikkatli kullanın!)"
            >
              <TrashIcon className="h-5 w-5" />
              Tümünü Sil
            </button>
          )}
          {totalCount > 0 && (
            <button
              onClick={async () => {
                const filterInfo = []
                if (stockType) filterInfo.push(`Tip: ${stockType === 'original' ? 'Ham Blok' : 'Kalan Parça'}`)
                if (status && status !== 'all') filterInfo.push(`Durum: ${status}`)
                if (searchTerm) filterInfo.push(`Arama: ${searchTerm}`)
                
                const filterText = filterInfo.length > 0 ? `\n\nFiltreler:\n${filterInfo.join('\n')}\n` : ''
                
                if (!confirm(`TÜM STOKU SİLMEK İSTEDİĞİNİZE EMİN MİSİNİZ?\n\nToplam ${totalCount.toLocaleString('tr-TR')} adet stok kaydı silinecek!${filterText}\nBu işlem geri alınamaz!`)) {
                  return
                }
                
                try {
                  // Önce tüm ID'leri al
                  const params = {}
                  if (stockType) params.stock_type = stockType
                  if (status && status !== 'all') params.status = status
                  if (searchTerm) params.search = searchTerm
                  
                  const response = await stockAPI.getAllIds(params)
                  const allIds = response.data.ids || []
                  
                  if (allIds.length === 0) {
                    toast.error('Silinecek stok bulunamadı')
                    return
                  }
                  
                  // Tümünü sil
                  await stockAPI.bulkDelete(allIds)
                  toast.success(`${allIds.length} adet stok kaydı silindi`)
                  setSelectedStocks(new Set())
                  await fetchStock()
                } catch (error) {
                  console.error('Tüm stok silme hatası:', error)
                  toast.error(error.response?.data?.detail || 'Stoklar silinirken hata oluştu')
                }
              }}
              className="btn-danger flex items-center gap-2"
              title="Filtrelere göre tüm stoku sil"
            >
              <TrashIcon className="h-5 w-5" />
              Tüm Stoku Sil ({totalCount})
            </button>
          )}
        </div>
      </div>

      {/* Add Stock Form */}
      {showAddForm && (
        <div className="card mb-6">
          <h2 className="text-xl font-semibold mb-4">Ham Sünger Stok Ekle (Manuel)</h2>
          
          <div className="bg-blue-50 p-4 rounded-lg mb-4">
            <p className="text-sm text-blue-800">
              <strong>💡 Bilgi:</strong> Ham sünger stokları products tablosundaki kodlarla eşleşmez. 
              Sadece boyutlarını (en, boy, yükseklik) girerek ekleyebilirsiniz.
            </p>
          </div>
          
          {/* Mode Selection - Daha küçük ve opsiyonel */}
          <div className="mb-4 flex gap-2 text-sm">
            <button
              onClick={() => setAddMode('manual')}
              className={`px-3 py-1 rounded font-medium ${
                addMode === 'manual'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Ham Sünger Ekle (Boyutlarla)
            </button>
            <button
              onClick={() => setAddMode('product')}
              className={`px-3 py-1 rounded font-medium ${
                addMode === 'product'
                  ? 'bg-primary-600 text-white'
                  : 'bg-gray-200 text-gray-700 hover:bg-gray-300'
              }`}
            >
              Ürün Kodu ile Ekle
            </button>
          </div>
          
          <div className="space-y-4">
            {addMode === 'manual' ? (
              // Manuel boyutlarla ekleme - Ham sünger için
              <>
                <div className="bg-gray-50 p-4 rounded-lg">
                  <p className="text-sm font-semibold text-gray-700 mb-3">Ham Sünger Boyutları</p>
                  <div className="grid grid-cols-1 md:grid-cols-3 gap-4">
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        En (Width) <span className="text-red-500">*</span> (cm)
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        min="0.01"
                        placeholder="Örn: 120"
                        value={manualWidth}
                        onChange={(e) => setManualWidth(e.target.value)}
                        className="input-field w-full"
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Boy (Length) <span className="text-red-500">*</span> (cm)
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        min="0.01"
                        placeholder="Örn: 180"
                        value={manualLength}
                        onChange={(e) => setManualLength(e.target.value)}
                        className="input-field w-full"
                        required
                      />
                    </div>
                    <div>
                      <label className="block text-sm font-medium text-gray-700 mb-2">
                        Yükseklik (Height) (cm)
                      </label>
                      <input
                        type="number"
                        step="0.01"
                        min="0"
                        placeholder="Varsayılan: 0"
                        value={manualHeight}
                        onChange={(e) => setManualHeight(e.target.value)}
                        className="input-field w-full"
                      />
                    </div>
                  </div>
                </div>
                
                <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Miktar (Adet) <span className="text-red-500">*</span>
                    </label>
                    <input
                      type="number"
                      min="1"
                      value={addQuantity}
                      onChange={(e) => setAddQuantity(parseInt(e.target.value) || 1)}
                      className="input-field w-full"
                      required
                    />
                    <p className="text-xs text-gray-500 mt-1">Aynı boyutlarda kaç adet eklenecek?</p>
                  </div>
                  <div>
                    <label className="block text-sm font-medium text-gray-700 mb-2">
                      Stok Kodu (Opsiyonel)
                    </label>
                    <input
                      type="text"
                      placeholder="Boş bırakılırsa otomatik oluşturulur"
                      value={manualStockCode}
                      onChange={(e) => setManualStockCode(e.target.value)}
                      className="input-field w-full"
                    />
                    <p className="text-xs text-gray-500 mt-1">Örn: HAM-001</p>
                  </div>
                </div>
                
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Notlar (Opsiyonel)
                  </label>
                  <textarea
                    placeholder="Ek açıklamalar (örn: Yeni gelen ham blok, Lot no: ...)"
                    value={manualNotes}
                    onChange={(e) => setManualNotes(e.target.value)}
                    className="input-field w-full"
                    rows="2"
                  />
                </div>
              </>
            ) : (
              // Ürün kodu ile ekleme
              <>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Ürün Seç (Products Tablosundan)
                  </label>
                  <div className="relative">
                    <input
                      type="text"
                      placeholder="Ürün kodu veya adı ile ara..."
                      value={searchProductTerm}
                      onChange={(e) => {
                        setSearchProductTerm(e.target.value)
                        searchProducts(e.target.value)
                      }}
                      className="input-field w-full"
                    />
                    {productSearchResults.length > 0 && (
                      <div className="absolute z-10 w-full mt-1 bg-white border border-gray-300 rounded-lg shadow-lg max-h-60 overflow-y-auto">
                        {productSearchResults.map((product) => (
                          <button
                            key={product.id}
                            onClick={() => {
                              setSelectedProduct(product)
                              setSearchProductTerm(product.stock_code)
                              setProductSearchResults([])
                            }}
                            className="w-full text-left px-4 py-2 hover:bg-gray-100 border-b border-gray-200 last:border-0"
                          >
                            <div className="font-medium">{product.stock_code}</div>
                            <div className="text-sm text-gray-600">{product.stock_name}</div>
                          </button>
                        ))}
                      </div>
                    )}
                  </div>
                  {selectedProduct && (
                    <div className="mt-2 p-2 bg-green-50 rounded">
                      <span className="text-sm">Seçili: {selectedProduct.stock_code} - {selectedProduct.stock_name}</span>
                    </div>
                  )}
                </div>
                <div>
                  <label className="block text-sm font-medium text-gray-700 mb-2">
                    Miktar <span className="text-red-500">*</span>
                  </label>
                  <input
                    type="number"
                    min="1"
                    value={addQuantity}
                    onChange={(e) => setAddQuantity(parseInt(e.target.value) || 1)}
                    className="input-field w-32"
                    required
                  />
                </div>
              </>
            )}
            
            <div className="flex gap-2 pt-4 border-t">
              <button 
                onClick={handleAddStock} 
                className="btn-primary flex-1"
                disabled={addMode === 'manual' && (!manualWidth || !manualLength)}
              >
                {addMode === 'manual' ? 'Ham Sünger Ekle' : 'Stok Ekle'}
              </button>
              <button onClick={resetForm} className="btn-secondary">
                İptal
              </button>
            </div>
          </div>
        </div>
      )}

      {/* Filters */}
      <div className="card mb-6">
        <form onSubmit={handleSearch}>
          <div className="grid grid-cols-1 md:grid-cols-4 gap-4">
            <div className="md:col-span-2 relative">
              <MagnifyingGlassIcon className="absolute left-3 top-1/2 transform -translate-y-1/2 h-5 w-5 text-gray-400" />
              <input
                type="text"
                placeholder="Stok kodu veya adı ile ara..."
                value={searchTerm}
                onChange={(e) => setSearchTerm(e.target.value)}
                className="input-field pl-10 w-full"
              />
            </div>
            <div>
              <select
                value={stockType}
                onChange={(e) => {
                  setStockType(e.target.value)
                  setPage(1)
                }}
                className="input-field w-full"
              >
                <option value="">Tüm Tipler</option>
                <option value="original">Ham Blok</option>
                <option value="remainder">Kalan Parça</option>
              </select>
            </div>
            <div>
              <select
                value={status}
                onChange={(e) => {
                  setStatus(e.target.value)
                  setPage(1)
                }}
                className="input-field w-full"
              >
                <option value="available">Kullanılabilir</option>
                <option value="all">Tüm Durumlar</option>
                <option value="reserved">Rezerve</option>
                <option value="used">Kullanıldı</option>
                <option value="discarded">İptal</option>
              </select>
            </div>
          </div>
          <div className="mt-4">
            <button type="submit" className="btn-primary">
              Ara
            </button>
          </div>
        </form>
      </div>

      {/* Stock Info */}
      <div className="card mb-6">
        <div className="flex justify-between items-center">
          <p className="text-gray-600">
            Toplam <span className="font-bold text-gray-900">{totalCount.toLocaleString('tr-TR')}</span> stok kaydı bulunmaktadır.
            {searchTerm && (
              <span className="ml-2">
                (<span className="font-semibold">{stock.length}</span> sonuç gösteriliyor)
              </span>
            )}
          </p>
          {stock.length > 0 && (
            <div className="flex items-center gap-2">
              {selectedStocks.size > 0 && (
                <span className="text-sm text-gray-600">
                  {selectedStocks.size} adet seçili
                </span>
              )}
              <button
                onClick={(e) => {
                  const allChecked = stock.length > 0 && selectedStocks.size === stock.length
                  if (allChecked) {
                    setSelectedStocks(new Set())
                  } else {
                    const allIds = new Set(stock.map(item => item.id))
                    setSelectedStocks(allIds)
                  }
                }}
                className="btn-secondary text-sm"
              >
                {stock.length > 0 && selectedStocks.size === stock.length ? 'Seçimi Kaldır' : 'Tümünü Seç'}
              </button>
            </div>
          )}
        </div>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : stock.length === 0 ? (
        <div className="card">
          <p className="text-gray-600 text-center py-8">
            {searchTerm ? 'Arama sonucu bulunamadı' : 'Henüz stok kaydı bulunmamaktadır'}
          </p>
        </div>
      ) : (
        <>
          {/* Stock Table */}
          <div className="card">
            <div className="table-container">
              <table className="table">
                <thead className="table-head">
                  <tr>
                    <th className="table-header w-12">
                      <div className="flex items-center gap-2">
                        <input
                          type="checkbox"
                          checked={stock.length > 0 && selectedStocks.size === stock.length}
                          onChange={handleSelectAll}
                          className="rounded"
                          title={stock.length > 0 && selectedStocks.size === stock.length ? "Tümünü Kaldır" : "Tümünü Seç"}
                        />
                        <span className="text-xs text-gray-500">
                          {selectedStocks.size > 0 && `(${selectedStocks.size})`}
                        </span>
                      </div>
                    </th>
                    <th className="table-header">Stok Kodu</th>
                    <th className="table-header">Ürün</th>
                    <th className="table-header">Tip</th>
                    <th className="table-header">Boyutlar</th>
                    <th className="table-header">Durum</th>
                    <th className="table-header">İşlemler</th>
                  </tr>
                </thead>
                <tbody className="table-body">
                  {stock.map((item) => (
                    <tr key={item.id} className="table-row">
                      <td className="table-cell">
                        <input
                          type="checkbox"
                          checked={selectedStocks.has(item.id)}
                          onChange={() => handleSelectStock(item.id)}
                          className="rounded"
                        />
                      </td>
                      <td className="table-cell font-medium">
                        {item.stock_code || '-'}
                      </td>
                      <td className="table-cell">
                        <div>
                          <div className="font-medium">{item.product_stock_code || '-'}</div>
                          <div className="text-sm text-gray-500">{item.product_stock_name || '-'}</div>
                        </div>
                      </td>
                      <td className="table-cell">
                        {getStockTypeBadge(item.stock_type)}
                      </td>
                      <td className="table-cell">
                        <div className="text-sm">
                          <div>En: {item.width || 0}</div>
                          <div>Boy: {item.length || 0}</div>
                          <div>Yük: {item.height || 0}</div>
                        </div>
                      </td>
                      <td className="table-cell">
                        {getStatusBadge(item.status)}
                      </td>
                      <td className="table-cell">
                        {item.status === 'available' && (
                          <button
                            onClick={() => handleDeleteStock(item.id)}
                            className="text-red-600 hover:text-red-700"
                            title="Sil"
                          >
                            <TrashIcon className="h-5 w-5" />
                          </button>
                        )}
                      </td>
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
              disabled={stock.length < itemsPerPage}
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

