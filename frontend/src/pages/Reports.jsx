import { useState, useEffect } from 'react'
import { reportsAPI } from '../utils/api'
import { ChartBarIcon } from '@heroicons/react/24/outline'

export default function Reports() {
  const [reports, setReports] = useState([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    fetchReports()
  }, [])

  const fetchReports = async () => {
    try {
      setLoading(true)
      // Simüle edilmiş - Backend hazır olunca gerçek API
      setReports([])
      setLoading(false)
    } catch (error) {
      console.error('Raporlar yüklenemedi:', error)
      setLoading(false)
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
      <div className="flex items-center mb-8">
        <ChartBarIcon className="h-8 w-8 text-primary-600 mr-3" />
        <h1 className="text-3xl font-bold text-gray-900">Raporlar</h1>
      </div>

      {reports.length === 0 ? (
        <div className="card">
          <p className="text-gray-600 text-center py-8">
            Henüz rapor bulunmamaktadır. Optimizasyon çalıştırdıktan sonra raporlar burada görünecektir.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 gap-6">
          {reports.map((report) => (
            <div key={report.id} className="card">
              <h2 className="text-xl font-bold text-gray-900 mb-4">
                {report.session_name}
              </h2>
              {/* Rapor detayları buraya eklenecek */}
            </div>
          ))}
        </div>
      )}
    </div>
  )
}

