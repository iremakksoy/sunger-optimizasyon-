import { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { ArrowUpTrayIcon, DocumentIcon } from '@heroicons/react/24/outline'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { ordersAPI } from '../utils/api'

export default function OrderUpload() {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const [toleranceMin, setToleranceMin] = useState(5)
  const [toleranceMax, setToleranceMax] = useState(10)
  const [uploadResult, setUploadResult] = useState(null)
  const navigate = useNavigate()

  const onDrop = (acceptedFiles, rejectedFiles) => {
    if (rejectedFiles && rejectedFiles.length > 0) {
      const rejection = rejectedFiles[0]
      if (rejection.errors && rejection.errors.length > 0) {
        const error = rejection.errors[0]
        if (error.code === 'file-invalid-type') {
          toast.error('Lütfen Excel dosyası (.xlsx veya .xls) seçin')
        } else {
          toast.error(`Dosya hatası: ${error.message}`)
        }
      }
      return
    }
    
    if (acceptedFiles.length > 0) {
      const selectedFile = acceptedFiles[0]
      // Dosya uzantısını kontrol et (manuel)
      const fileName = selectedFile.name.toLowerCase()
      if (!fileName.endsWith('.xlsx') && !fileName.endsWith('.xls')) {
        toast.error('Lütfen Excel dosyası (.xlsx veya .xls) seçin')
        return
      }
      setFile(selectedFile)
      toast.success(`Dosya seçildi: ${selectedFile.name}`)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    // Tüm dosyaları kabul et - backend kontrol edecek
    multiple: false,
  })

  const handleUpload = async () => {
    if (!file) {
      toast.error('Lütfen bir Excel dosyası seçin')
      return
    }

    if (toleranceMin < 0 || toleranceMax < 0 || toleranceMin > toleranceMax) {
      toast.error('Tolerans değerleri geçersiz')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)
    formData.append('tolerance_min', toleranceMin)
    formData.append('tolerance_max', toleranceMax)

    try {
      const response = await ordersAPI.upload(formData)
      const result = response.data
      
      setUploadResult({
        success: true,
        message: result.message || 'Siparişler başarıyla yüklendi!',
        orders: result.orders || 0,
        items: result.items || 0,
        skipped_items: result.skipped_items || 0
      })
      
      toast.success(result.message || 'Siparişler başarıyla yüklendi!')
      
      // 3 saniye sonra siparişler sayfasına yönlendir
      setTimeout(() => {
        navigate('/orders')
      }, 3000)
    } catch (error) {
      console.error('Upload error:', error)
      const errorMsg = error.response?.data?.detail || 'Sipariş yüklenirken hata oluştu'
      setUploadResult({
        success: false,
        message: errorMsg
      })
      toast.error(errorMsg)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div>
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Sipariş Yükle</h1>

      <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        {/* Upload Area */}
        <div className="lg:col-span-2">
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Excel Dosyası Yükle</h2>
            
            <div
              {...getRootProps()}
              className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
                isDragActive
                  ? 'border-primary-500 bg-primary-50'
                  : 'border-gray-300 hover:border-primary-400'
              }`}
            >
              <input {...getInputProps()} />
              
              {file ? (
                <div className="flex flex-col items-center">
                  <DocumentIcon className="h-12 w-12 text-green-500 mb-4" />
                  <p className="text-lg font-medium text-gray-900">{file.name}</p>
                  <p className="text-sm text-gray-500 mt-2">
                    {(file.size / 1024).toFixed(2)} KB
                  </p>
                  <button
                    onClick={(e) => {
                      e.stopPropagation()
                      setFile(null)
                    }}
                    className="mt-4 text-sm text-red-600 hover:text-red-700"
                  >
                    Dosyayı Kaldır
                  </button>
                </div>
              ) : (
                <div className="flex flex-col items-center">
                  <ArrowUpTrayIcon className="h-12 w-12 text-gray-400 mb-4" />
                  <p className="text-lg font-medium text-gray-900 mb-2">
                    {isDragActive ? 'Dosyayı buraya bırakın' : 'Dosya seçin veya sürükleyin'}
                  </p>
                  <p className="text-sm text-gray-500">
                    Excel dosyaları (.xlsx, .xls)
                  </p>
                </div>
              )}
            </div>
          </div>
        </div>

        {/* Settings */}
        <div className="lg:col-span-1">
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Ayarlar</h2>
            
            <div className="space-y-4">
              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Minimum Tolerans (%)
                </label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  value={toleranceMin}
                  onChange={(e) => setToleranceMin(parseFloat(e.target.value))}
                  className="input-field"
                />
              </div>

              <div>
                <label className="block text-sm font-medium text-gray-700 mb-2">
                  Maksimum Tolerans (%)
                </label>
                <input
                  type="number"
                  min="0"
                  max="100"
                  value={toleranceMax}
                  onChange={(e) => setToleranceMax(parseFloat(e.target.value))}
                  className="input-field"
                />
              </div>

              <div className="pt-4">
                <button
                  onClick={handleUpload}
                  disabled={!file || uploading}
                  className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
                >
                  {uploading ? 'Yükleniyor...' : 'Siparişleri Yükle'}
                </button>
              </div>
            </div>
          </div>
        </div>
      </div>

      {/* Upload Result */}
      {uploadResult && (
        <div className={`card mt-6 ${uploadResult.success ? 'border-green-500' : 'border-red-500'}`}>
          <h2 className={`text-xl font-semibold mb-4 ${uploadResult.success ? 'text-green-700' : 'text-red-700'}`}>
            {uploadResult.success ? '✅ Yükleme Başarılı' : '❌ Yükleme Başarısız'}
          </h2>
          
          {uploadResult.success && (
            <div className="space-y-2">
              <p className="text-gray-700">{uploadResult.message}</p>
              <div className="grid grid-cols-3 gap-4 mt-4">
                <div className="bg-blue-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-blue-600">{uploadResult.orders}</div>
                  <div className="text-sm text-blue-800">Sipariş</div>
                </div>
                <div className="bg-green-50 p-4 rounded-lg">
                  <div className="text-2xl font-bold text-green-600">{uploadResult.items}</div>
                  <div className="text-sm text-green-800">Sipariş Kalemi</div>
                </div>
                {uploadResult.skipped_items > 0 && (
                  <div className="bg-yellow-50 p-4 rounded-lg">
                    <div className="text-2xl font-bold text-yellow-600">{uploadResult.skipped_items}</div>
                    <div className="text-sm text-yellow-800">Atlanan Kalem</div>
                  </div>
                )}
              </div>
              {uploadResult.skipped_items > 0 && (
                <div className="mt-4 p-4 bg-yellow-50 rounded-lg">
                  <p className="text-yellow-800 font-semibold">
                    ⚠️ {uploadResult.skipped_items} sipariş kalemi ürün bulunamadığı için atlandı
                  </p>
                  <p className="text-sm text-yellow-700 mt-2">
                    Bu kalemler için ürün kataloğunda (products tablosunda) ilgili stok kodları bulunmalıdır.
                  </p>
                </div>
              )}
              <p className="text-sm text-gray-500 mt-4">
                3 saniye sonra siparişler sayfasına yönlendirileceksiniz...
              </p>
            </div>
          )}
          
          {!uploadResult.success && (
            <p className="text-red-700">{uploadResult.message}</p>
          )}
        </div>
      )}

      {/* Instructions */}
      <div className="card mt-6">
        <h2 className="text-xl font-bold text-gray-900 mb-4">Kullanım Talimatları</h2>
        <div className="space-y-4">
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Excel Dosyası Formatı:</h3>
            <p className="text-gray-600 mb-2">Excel dosyanızda şu sütunlar bulunmalıdır:</p>
            <ul className="list-disc list-inside space-y-1 text-gray-600 ml-4">
              <li><strong>Sipariş Tarihi</strong> veya <strong>Fiş Tarihi</strong> - Sipariş tarihi</li>
              <li><strong>Sipariş No</strong> veya <strong>Fiş No</strong> - Sipariş numarası</li>
              <li><strong>Cari Kodu</strong> veya <strong>Müşteri Kodu</strong> - Müşteri kodu</li>
              <li><strong>Cari Adı</strong> veya <strong>Müşteri Adı</strong> - Müşteri adı</li>
              <li><strong>Ana Ürün Kodu</strong> veya <strong>Ana Urun Kodu</strong> - Ürün stok kodu (products tablosundaki stock_code ile eşleşmeli)</li>
              <li><strong>Ana Ürün Adı</strong> veya <strong>Ana Urun Adı</strong> - Ürün adı</li>
              <li><strong>Mik</strong> veya <strong>Miktar</strong> - Sipariş miktarı</li>
              <li><strong>Teslim Tarihi</strong> (opsiyonel) - Belirtilmezse sipariş tarihinden 15 gün sonra hesaplanır</li>
            </ul>
          </div>
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Tolerans Ayarları:</h3>
            <p className="text-gray-600">
              Tolerans değerleri sipariş miktarındaki esnekliği belirler. Örneğin %5-10 tolerans ile 
              sipariş miktarının %5'i kadar eksik veya %10'u kadar fazla teslimat yapılabilir.
            </p>
          </div>
          <div>
            <h3 className="font-semibold text-gray-900 mb-2">Önemli Notlar:</h3>
            <ul className="list-disc list-inside space-y-1 text-gray-600 ml-4">
              <li>Ana Ürün Kodu, products tablosundaki stock_code ile eşleşmelidir</li>
              <li>Eşleşmeyen ürünler atlanır ve yükleme sonucunda bildirilir</li>
              <li>Yükleme işlemi tamamlandıktan sonra siparişler listesinde görünecektir</li>
              <li>Aynı sipariş numarası tekrar yüklenirse güncellenir</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}

