import { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { stockAPI } from '../utils/api'
import { ArrowUpTrayIcon, DocumentArrowUpIcon } from '@heroicons/react/24/outline'
import toast from 'react-hot-toast'

export default function StockUpload() {
  const [uploading, setUploading] = useState(false)
  const [uploadResult, setUploadResult] = useState(null)

  const onDrop = async (acceptedFiles) => {
    if (acceptedFiles.length === 0) {
      toast.error('Lütfen bir Excel dosyası seçin')
      return
    }

    const file = acceptedFiles[0]
    
    // Dosya adını küçük harfe çevirerek kontrol et (case-insensitive)
    const fileNameLower = file.name.toLowerCase()
    if (!fileNameLower.endsWith('.xlsx') && !fileNameLower.endsWith('.xls')) {
      toast.error('Sadece Excel dosyaları (.xlsx, .xls) kabul edilir')
      return
    }

    setUploading(true)
    setUploadResult(null)

    try {
      const formData = new FormData()
      formData.append('file', file)

      const response = await stockAPI.upload(formData)
      
      console.log('Stok yükleme response:', response.data)
      
      setUploadResult({
        success: true,
        message: response.data.message || 'Stok başarıyla yüklendi',
        createdCount: response.data.created_count || 0,
        skippedCount: response.data.skipped_count || 0,
        errors: response.data.errors || [],
        skipped: response.data.skipped || [],
        errorCount: response.data.error_count || 0
      })
      
      // Toast mesajı
      const toastMessage = response.data.message || 'Stok başarıyla yüklendi'
      if (response.data.error_count > 0) {
        toast.success(`${toastMessage} (${response.data.error_count} hata)`, { duration: 5000 })
      } else {
        toast.success(toastMessage)
      }
    } catch (error) {
      console.error('Stok yükleme hatası:', error)
      const errorMessage = error.response?.data?.detail || 'Stok yüklenirken hata oluştu'
      toast.error(errorMessage)
      setUploadResult({
        success: false,
        message: errorMessage
      })
    } finally {
      setUploading(false)
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    multiple: false,
    // Tüm dosyaları kabul et - kontrolü manuel yapıyoruz
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls']
    }
  })

  return (
    <div>
      <div className="mb-8">
        <h1 className="text-3xl font-bold text-gray-900">Stok Excel Yükle</h1>
        <p className="text-gray-600 mt-2">
          Excel dosyasından stok miktarlarını toplu olarak yükleyebilirsiniz.
        </p>
      </div>

      {/* Excel Format Bilgisi */}
      <div className="card mb-6">
        <h2 className="text-xl font-semibold text-gray-900 mb-4">Excel Formatı - İki Format Destekleniyor</h2>
        <div className="space-y-4 text-gray-600">
          
          {/* FORMAT 1 */}
          <div className="border-l-4 border-blue-500 pl-4 mb-4">
            <h3 className="font-semibold text-lg text-gray-900 mb-2">📦 Format 1: Boyut Bazlı (Ham Sünger Stok Yükleme)</h3>
            <div className="space-y-2">
              <p className="font-semibold">Zorunlu Sütunlar:</p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li><strong>En (Width):</strong> Süngerin genişliği (cm)</li>
                <li><strong>Boy (Length):</strong> Süngerin uzunluğu (cm)</li>
                <li><strong>Miktar (Quantity):</strong> Kaç adet stok ekleneceği</li>
              </ul>
              <p className="font-semibold mt-2">Opsiyonel Sütunlar:</p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li><strong>Yükseklik (Height):</strong> Süngerin yüksekliği (cm) - Varsayılan: 0</li>
                <li><strong>Stok Kodu:</strong> Özel stok kodu - Otomatik oluşturulur (HAM-YYYYMMDD-XXXXX)</li>
                <li><strong>Notlar:</strong> Ek açıklamalar</li>
              </ul>
              <div className="mt-2 p-3 bg-gray-50 rounded text-sm">
                <p className="font-semibold mb-1">Örnek:</p>
                <table className="text-xs border-collapse border border-gray-300 w-full">
                  <thead>
                    <tr className="bg-gray-200">
                      <th className="border border-gray-300 px-2 py-1">En</th>
                      <th className="border border-gray-300 px-2 py-1">Boy</th>
                      <th className="border border-gray-300 px-2 py-1">Yükseklik</th>
                      <th className="border border-gray-300 px-2 py-1">Miktar</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="border border-gray-300 px-2 py-1">120</td>
                      <td className="border border-gray-300 px-2 py-1">180</td>
                      <td className="border border-gray-300 px-2 py-1">3</td>
                      <td className="border border-gray-300 px-2 py-1">5</td>
                    </tr>
                  </tbody>
                </table>
              </div>
            </div>
          </div>

          {/* FORMAT 2 */}
          <div className="border-l-4 border-green-500 pl-4">
            <h3 className="font-semibold text-lg text-gray-900 mb-2">📊 Format 2: Malzeme Kodu Bazlı (ERP/Depo Formatı)</h3>
            <div className="bg-green-50 p-3 rounded-lg mb-2">
              <p className="text-green-900 text-sm font-semibold mb-1">✅ Bu format ürün kataloğundaki kodlarla eşleşir!</p>
              <p className="text-green-800 text-xs">
                Products tablosundaki <strong>stock_code</strong> ile eşleşen malzeme kodları kullanılır.
                Sistem otomatik olarak ürün boyutlarını kullanır ve M3'ten adete çevirir.
              </p>
            </div>
            <div className="space-y-2">
              <p className="font-semibold">Zorunlu Sütunlar:</p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li><strong>Malzeme (Sınıfı) Kodu:</strong> Products tablosundaki stock_code ile eşleşmeli</li>
                <li><strong>Fiili Stok:</strong> M3 cinsinden stok miktarı (virgül veya nokta ile)</li>
              </ul>
              <p className="font-semibold mt-2">Opsiyonel Sütunlar:</p>
              <ul className="list-disc list-inside space-y-1 ml-4">
                <li><strong>Malzeme (Sınıfı) Açıklaması:</strong> Notlar için kullanılır</li>
              </ul>
              <div className="mt-2 p-3 bg-gray-50 rounded text-sm">
                <p className="font-semibold mb-1">Örnek:</p>
                <table className="text-xs border-collapse border border-gray-300 w-full">
                  <thead>
                    <tr className="bg-gray-200">
                      <th className="border border-gray-300 px-2 py-1">Malzeme (Sınıfı) Kodu</th>
                      <th className="border border-gray-300 px-2 py-1">Fiili Stok</th>
                      <th className="border border-gray-300 px-2 py-1">Malzeme (Sınıfı) Açıklaması</th>
                    </tr>
                  </thead>
                  <tbody>
                    <tr>
                      <td className="border border-gray-300 px-2 py-1">10141BLK.200</td>
                      <td className="border border-gray-300 px-2 py-1">95,04</td>
                      <td className="border border-gray-300 px-2 py-1">14 DNS STANDART 200 BLOK</td>
                    </tr>
                    <tr>
                      <td className="border border-gray-300 px-2 py-1">10141BLK.210</td>
                      <td className="border border-gray-300 px-2 py-1">93,19</td>
                      <td className="border border-gray-300 px-2 py-1">14 DNS STANDART 210 BLOK</td>
                    </tr>
                  </tbody>
                </table>
                <p className="text-xs text-gray-500 mt-2">
                  ⚠️ Not: Fiili Stok M3 cinsinden olmalıdır. Sistem otomatik olarak ürün boyutlarına göre adete çevirir.
                </p>
              </div>
            </div>
          </div>

        </div>
      </div>

      {/* Upload Area */}
      <div className="card">
        <div
          {...getRootProps()}
          className={`border-2 border-dashed rounded-lg p-12 text-center cursor-pointer transition-colors ${
            isDragActive
              ? 'border-primary-500 bg-primary-50'
              : 'border-gray-300 hover:border-primary-400 hover:bg-gray-50'
          } ${uploading ? 'opacity-50 cursor-not-allowed' : ''}`}
        >
          <input {...getInputProps()} disabled={uploading} />
          
          {uploading ? (
            <div className="space-y-4">
              <div className="animate-spin rounded-full h-12 w-12 border-b-2 border-primary-600 mx-auto"></div>
              <p className="text-gray-600">Stok yükleniyor, lütfen bekleyin...</p>
            </div>
          ) : (
            <div className="space-y-4">
              <DocumentArrowUpIcon className="h-16 w-16 text-gray-400 mx-auto" />
              {isDragActive ? (
                <p className="text-primary-600 font-semibold">Dosyayı buraya bırakın</p>
              ) : (
                <>
                  <p className="text-gray-600">
                    Excel dosyasını buraya sürükleyip bırakın
                  </p>
                  <p className="text-gray-500 text-sm">veya</p>
                  <button className="btn-primary inline-flex items-center gap-2">
                    <ArrowUpTrayIcon className="h-5 w-5" />
                    Dosya Seç
                  </button>
                  <p className="text-gray-500 text-sm">
                    Sadece .xlsx veya .xls dosyaları kabul edilir
                  </p>
                </>
              )}
            </div>
          )}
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
              <p className="text-green-600 font-semibold">
                ✅ {uploadResult.createdCount || uploadResult.created_count || 0} adet stok eklendi
              </p>
              
              {/* Atlanan satırlar (0 stok vb.) */}
              {(uploadResult.skippedCount || uploadResult.skipped_count || 0) > 0 && (
                <div className="mt-4 p-4 bg-blue-50 rounded-lg">
                  <p className="text-blue-800 font-semibold">
                    ℹ️ {uploadResult.skippedCount || uploadResult.skipped_count || 0} satır atlandı (0 veya geçersiz stok)
                  </p>
                  {(uploadResult.skipped || []) && (uploadResult.skipped || []).length > 0 && (
                    <div className="mt-2">
                      <p className="text-sm text-blue-700 mb-2">Atlanan satırlar (ilk 5):</p>
                      <ul className="list-disc list-inside text-sm text-blue-600 ml-4">
                        {uploadResult.skipped.map((skip, idx) => (
                          <li key={idx}>{skip}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
              
              {/* Gerçek hatalar (ürün bulunamadı vb.) */}
              {(uploadResult.errorCount || uploadResult.error_count || 0) > 0 && (
                <div className="mt-4 p-4 bg-yellow-50 rounded-lg">
                  <p className="text-yellow-800 font-semibold">
                    ⚠️ {uploadResult.errorCount || uploadResult.error_count || 0} satır işlenirken hata oluştu
                  </p>
                  {(uploadResult.errors || []) && (uploadResult.errors || []).length > 0 && (
                    <div className="mt-2">
                      <p className="text-sm text-yellow-700 mb-2">Hatalar (ilk 10):</p>
                      <ul className="list-disc list-inside text-sm text-yellow-600 ml-4">
                        {uploadResult.errors.map((error, idx) => (
                          <li key={idx}>{error}</li>
                        ))}
                      </ul>
                    </div>
                  )}
                </div>
              )}
            </div>
          )}
          
          {!uploadResult.success && (
            <p className="text-red-700">{uploadResult.message}</p>
          )}
        </div>
      )}
    </div>
  )
}

