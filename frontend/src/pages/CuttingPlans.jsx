import { useState, useEffect } from 'react'
import { useSearchParams } from 'react-router-dom'
import { cuttingPlansAPI } from '../utils/api'

export default function CuttingPlans() {
  const [plans, setPlans] = useState([])
  const [loading, setLoading] = useState(true)
  const [selectedPlan, setSelectedPlan] = useState(null)
  const [searchParams] = useSearchParams()
  const sessionId = searchParams.get('session_id')

  useEffect(() => {
    fetchPlans()
  }, [sessionId])

  const fetchPlans = async () => {
    try {
      setLoading(true)
      const response = await cuttingPlansAPI.getAll(sessionId)
      setPlans(response.data || [])
      setLoading(false)
    } catch (error) {
      console.error('Kesim planları yüklenemedi:', error)
      setPlans([])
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
      <h1 className="text-3xl font-bold text-gray-900 mb-8">Kesim Planları</h1>

      {plans.length === 0 ? (
        <div className="card">
          <p className="text-gray-600 text-center py-8">
            Henüz kesim planı bulunmamaktadır. Optimizasyon çalıştırdıktan sonra planlar burada görünecektir.
          </p>
        </div>
      ) : (
        <div className="grid grid-cols-1 lg:grid-cols-3 gap-6">
          {/* Plans List */}
          <div className="lg:col-span-1">
            <div className="card">
              <h2 className="text-xl font-bold text-gray-900 mb-4">Planlar</h2>
              <div className="space-y-2">
                {plans.map((plan) => (
                  <div
                    key={plan.id}
                    onClick={() => setSelectedPlan(plan)}
                    className="p-4 border border-gray-200 rounded-lg cursor-pointer hover:border-primary-500 hover:bg-primary-50 transition-colors"
                  >
                    <p className="font-medium text-gray-900">{plan.plan_no}</p>
                    <p className="text-sm text-gray-600">Fire: %{plan.waste_percentage}</p>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {/* Plan Details */}
          <div className="lg:col-span-2">
            {selectedPlan && (
              <div className="card">
                <h2 className="text-xl font-bold text-gray-900 mb-4">
                  Plan Detayları: {selectedPlan.plan_no}
                </h2>
                
                {/* Plan Bilgileri */}
                <div className="grid grid-cols-2 md:grid-cols-4 gap-4 mb-6">
                  <div>
                    <p className="text-sm text-gray-600">Kaynak Boyutlar</p>
                    <p className="text-lg font-semibold">
                      {selectedPlan.source_width} × {selectedPlan.source_length} × {selectedPlan.source_height} cm
                    </p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Toplam Hacim</p>
                    <p className="text-lg font-semibold">{selectedPlan.total_volume?.toFixed(2) || 0} cm³</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Kullanılan Hacim</p>
                    <p className="text-lg font-semibold">{selectedPlan.used_volume?.toFixed(2) || 0} cm³</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Fire Hacmi</p>
                    <p className="text-lg font-semibold text-red-600">{selectedPlan.waste_volume?.toFixed(2) || 0} cm³</p>
                  </div>
                  <div>
                    <p className="text-sm text-gray-600">Fire Yüzdesi</p>
                    <p className="text-lg font-semibold text-red-600">%{selectedPlan.waste_percentage?.toFixed(2) || 0}</p>
                  </div>
                </div>

                {/* Plan Items (3D Kesim Kalemleri) */}
                {selectedPlan.items && selectedPlan.items.length > 0 && (
                  <div className="mt-6">
                    <h3 className="text-lg font-bold text-gray-900 mb-4">Kesim Kalemleri</h3>
                    <div className="overflow-x-auto">
                      <table className="min-w-full divide-y divide-gray-200">
                        <thead className="bg-gray-50">
                          <tr>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Pozisyon (X, Y, Z)
                            </th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Boyutlar (W × L × H)
                            </th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Miktar
                            </th>
                            <th className="px-4 py-3 text-left text-xs font-medium text-gray-500 uppercase tracking-wider">
                              Hacim
                            </th>
                          </tr>
                        </thead>
                        <tbody className="bg-white divide-y divide-gray-200">
                          {selectedPlan.items.map((item, idx) => (
                            <tr key={idx} className="hover:bg-gray-50">
                              <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                                ({item.position_x?.toFixed(2) || 0}, {item.position_y?.toFixed(2) || 0}, {item.position_z?.toFixed(2) || 0})
                              </td>
                              <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                                {item.cut_width} × {item.cut_length} × {item.cut_height || 0} cm
                              </td>
                              <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                                {item.cut_quantity}
                              </td>
                              <td className="px-4 py-3 whitespace-nowrap text-sm text-gray-900">
                                {((item.cut_width * item.cut_length * (item.cut_height || 0)) * item.cut_quantity).toFixed(2)} cm³
                              </td>
                            </tr>
                          ))}
                        </tbody>
                      </table>
                    </div>
                  </div>
                )}
              </div>
            )}
          </div>
        </div>
      )}
    </div>
  )
}

