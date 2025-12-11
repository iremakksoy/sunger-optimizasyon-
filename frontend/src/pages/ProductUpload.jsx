import { useState } from 'react'
import { useDropzone } from 'react-dropzone'
import { ArrowUpTrayIcon, DocumentIcon, CubeIcon } from '@heroicons/react/24/outline'
import { useNavigate } from 'react-router-dom'
import toast from 'react-hot-toast'
import { productsAPI } from '../utils/api'

export default function ProductUpload() {
  const [file, setFile] = useState(null)
  const [uploading, setUploading] = useState(false)
  const navigate = useNavigate()

  const onDrop = (acceptedFiles) => {
    if (acceptedFiles.length > 0) {
      setFile(acceptedFiles[0])
    }
  }

  const { getRootProps, getInputProps, isDragActive } = useDropzone({
    onDrop,
    accept: {
      'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'],
      'application/vnd.ms-excel': ['.xls'],
    },
    multiple: false,
  })

  const handleUpload = async () => {
    if (!file) {
      toast.error('Lütfen bir Excel dosyası seçin')
      return
    }

    setUploading(true)
    const formData = new FormData()
    formData.append('file', file)

    try {
      const response = await productsAPI.upload(formData)
      toast.success('Ürün kataloğu başarıyla yüklendi!')
      setFile(null)
      navigate('/products')
    } catch (error) {
      console.error('Upload error:', error)
      const errorMsg = error.response?.data?.detail || 'Ürün kataloğu yüklenirken hata oluştu'
      toast.error(errorMsg)
    } finally {
      setUploading(false)
    }
  }

  return (
    <div>
      <div className="flex items-center mb-8">
        <CubeIcon className="h-8 w-8 text-primary-600 mr-3" />
        <h1 className="text-3xl font-bold text-gray-900">Ürün Kataloğu Yükle</h1>
      </div>

      <div className="grid grid-cols-1 lg:grid-cols-2 gap-6">
        {/* Upload Area */}
        <div>
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Product Excel Dosyası Yükle</h2>
            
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

            <div className="mt-6">
              <button
                onClick={handleUpload}
                disabled={!file || uploading}
                className="btn-primary w-full disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {uploading ? 'Yükleniyor...' : 'Ürün Kataloğunu Yükle'}
              </button>
            </div>
          </div>
        </div>

        {/* Instructions */}
        <div>
          <div className="card">
            <h2 className="text-xl font-bold text-gray-900 mb-4">Kullanım Talimatları</h2>
            <ul className="list-disc list-inside space-y-2 text-gray-600">
              <li>Product.xlsx dosyasını yükleyin</li>
              <li>Excel dosyasında şu sütunlar bulunmalıdır:</li>
              <ul className="list-circle list-inside ml-6 mt-2 space-y-1">
                <li>LOGICALREF</li>
                <li>DRM</li>
                <li>Stok Kodu</li>
                <li>Stok Adı</li>
                <li>GrupKodu</li>
                <li>En, Boy, Yüks.</li>
                <li>Birim</li>
                <li>DNS</li>
                <li>Kesim, Renk, Mukav.</li>
              </ul>
              <li>Yükleme işlemi tamamlandıktan sonra ürünler listesinde görünecektir</li>
              <li>Mevcut ürünler güncellenecektir</li>
            </ul>
          </div>
        </div>
      </div>
    </div>
  )
}

