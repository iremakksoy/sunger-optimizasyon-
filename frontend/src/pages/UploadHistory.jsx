import { useEffect, useState } from 'react'
import { uploadHistoryAPI } from '../utils/api'
import { TrashIcon, DocumentIcon, CheckCircleIcon, XCircleIcon, ClockIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'
import { format } from 'date-fns'
import { tr } from 'date-fns/locale'

export default function UploadHistory() {
  const [uploads, setUploads] = useState([])
  const [loading, setLoading] = useState(true)
  const [uploadType, setUploadType] = useState('') // '' = all, 'stock', 'orders'
  const [page, setPage] = useState(1)
  const [totalCount, setTotalCount] = useState(0)
  const itemsPerPage = 20

  useEffect(() => {
    fetchUploads()
  }, [page, uploadType])

  const fetchUploads = async () => {
    try {
      setLoading(true)
      const params = {
        limit: itemsPerPage,
        offset: (page - 1) * itemsPerPage
      }
      
      if (uploadType) {
        params.upload_type = uploadType
      }
      
      const response = await uploadHistoryAPI.getAll(params)
      const uploadsData = response.data || []
      setUploads(uploadsData)
      
      // Toplam sayı
      const countResponse = await uploadHistoryAPI.getCount({
        upload_type: uploadType || undefined
      })
      setTotalCount(countResponse.data.count || 0)
      
      setLoading(false)
    } catch (error) {
      console.error('Yükleme geçmişi yüklenemedi:', error)
      toast.error('Yükleme geçmişi yüklenirken hata oluştu')
      setUploads([])
      setLoading(false)
    }
  }

  const handleDelete = async (uploadId, fileName, uploadType) => {
    const uploadTypeText = uploadType === 'stock' ? 'stok' : 'sipariş'
    
    if (!confirm(`"${fileName}" Excel dosyasından yüklenen tüm ${uploadTypeText} kayıtları silinecek. Bu işlem geri alınamaz. Devam etmek istediğinize emin misiniz?`)) {
      return
    }

    try {
      const response = await uploadHistoryAPI.delete(uploadId)
      toast.success(response.data.message || 'Excel yüklemesi ve kayıtları silindi')
      await fetchUploads()
    } catch (error) {
      console.error('Silme hatası:', error)
      toast.error(error.response?.data?.detail || 'Silme işlemi başarısız oldu')
    }
  }

  const getStatusIcon = (status) => {
    switch (status) {
      case 'completed':
        return <CheckCircleIcon className="h-5 w-5 text-green-500" />
      case 'failed':
        return <XCircleIcon className="h-5 w-5 text-red-500" />
      case 'partial':
        return <ClockIcon className="h-5 w-5 text-yellow-500" />
      default:
        return <ClockIcon className="h-5 w-5 text-gray-500" />
    }
  }

  const getStatusText = (status) => {
    switch (status) {
      case 'completed':
        return <span className="px-2 py-1 text-xs font-semibold rounded bg-green-100 text-green-800">Tamamlandı</span>
      case 'failed':
        return <span className="px-2 py-1 text-xs font-semibold rounded bg-red-100 text-red-800">Başarısız</span>
      case 'partial':
        return <span className="px-2 py-1 text-xs font-semibold rounded bg-yellow-100 text-yellow-800">Kısmen</span>
      default:
        return <span className="px-2 py-1 text-xs font-semibold rounded bg-gray-100 text-gray-800">İşleniyor</span>
    }
  }

  const formatFileSize = (bytes) => {
    if (!bytes) return '-'
    if (bytes < 1024) return `${bytes} B`
    if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`
    return `${(bytes / (1024 * 1024)).toFixed(1)} MB`
  }

  return (
    <div>
      <div className="flex justify-between items-center mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Yüklenen Excel Dosyaları</h1>
      </div>

      {/* Filters */}
      <div className="card mb-6">
        <div className="flex gap-4 items-center">
          <label className="text-sm font-medium text-gray-700">Tip:</label>
          <select
            value={uploadType}
            onChange={(e) => {
              setUploadType(e.target.value)
              setPage(1)
            }}
            className="input-field w-48"
          >
            <option value="">Tüm Tipler</option>
            <option value="stock">Stok</option>
            <option value="orders">Sipariş</option>
          </select>
        </div>
      </div>

      {/* Upload Info */}
      <div className="card mb-6">
        <p className="text-gray-600">
          Toplam <span className="font-bold text-gray-900">{totalCount.toLocaleString('tr-TR')}</span> Excel yüklemesi bulunmaktadır.
        </p>
      </div>

      {loading ? (
        <div className="flex items-center justify-center h-64">
          <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600"></div>
        </div>
      ) : uploads.length === 0 ? (
        <div className="card">
          <p className="text-gray-600 text-center py-8">
            Henüz Excel yüklemesi bulunmamaktadır
          </p>
        </div>
      ) : (
        <>
          {/* Uploads Table */}
          <div className="card">
            <div className="table-container">
              <table className="table">
                <thead className="table-head">
                  <tr>
                    <th className="table-header">Dosya Adı</th>
                    <th className="table-header">Tip</th>
                    <th className="table-header">Yüklenen</th>
                    <th className="table-header">Kayıt Sayısı</th>
                    <th className="table-header">Durum</th>
                    <th className="table-header">Mevcut Kayıt</th>
                    <th className="table-header">İşlemler</th>
                  </tr>
                </thead>
                <tbody className="table-body">
                  {uploads.map((upload) => (
                    <tr key={upload.id} className="table-row">
                      <td className="table-cell">
                        <div className="flex items-center gap-2">
                          <DocumentIcon className="h-5 w-5 text-gray-400" />
                          <div>
                            <div className="font-medium">{upload.file_name}</div>
                            <div className="text-xs text-gray-500">
                              {formatFileSize(upload.file_size)}
                            </div>
                          </div>
                        </div>
                      </td>
                      <td className="table-cell">
                        {upload.upload_type === 'stock' ? (
                          <span className="px-2 py-1 text-xs font-semibold rounded bg-blue-100 text-blue-800">Stok</span>
                        ) : (
                          <span className="px-2 py-1 text-xs font-semibold rounded bg-purple-100 text-purple-800">Sipariş</span>
                        )}
                      </td>
                      <td className="table-cell">
                        <div className="text-sm">
                          <div>{format(new Date(upload.uploaded_at), 'dd.MM.yyyy HH:mm', { locale: tr })}</div>
                          {upload.uploaded_by_name && (
                            <div className="text-xs text-gray-500">{upload.uploaded_by_name}</div>
                          )}
                        </div>
                      </td>
                      <td className="table-cell">
                        <div className="text-sm">
                          <div className="font-medium">{upload.records_count || 0}</div>
                          <div className="text-xs text-gray-500">yüklendi</div>
                        </div>
                      </td>
                      <td className="table-cell">
                        <div className="flex items-center gap-2">
                          {getStatusIcon(upload.status)}
                          {getStatusText(upload.status)}
                        </div>
                        {upload.error_message && (
                          <div className="text-xs text-red-600 mt-1">{upload.error_message}</div>
                        )}
                      </td>
                      <td className="table-cell">
                        <div className="text-sm">
                          <div className="font-medium text-green-600">{upload.current_records_count || 0}</div>
                          <div className="text-xs text-gray-500">mevcut</div>
                        </div>
                      </td>
                      <td className="table-cell">
                        {upload.current_records_count > 0 && (
                          <button
                            onClick={() => handleDelete(upload.id, upload.file_name, upload.upload_type)}
                            className="text-red-600 hover:text-red-700"
                            title="Excel ve kayıtlarını sil"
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
              disabled={uploads.length < itemsPerPage}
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

