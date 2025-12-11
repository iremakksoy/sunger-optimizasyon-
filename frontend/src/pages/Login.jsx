import { useState, useEffect } from 'react'
import { useNavigate } from 'react-router-dom'
import { GoogleLogin } from '@react-oauth/google'
import { authAPI } from '../utils/api'
import toast from 'react-hot-toast'
import { useAuth } from '../contexts/AuthContext'

export default function Login() {
  const navigate = useNavigate()
  const { login, isAuthenticated } = useAuth()
  const [loading, setLoading] = useState(false)

  useEffect(() => {
    // Eğer zaten giriş yapılmışsa dashboard'a yönlendir
    if (isAuthenticated) {
      navigate('/dashboard')
    }
  }, [isAuthenticated, navigate])

  const handleGoogleSuccess = async (credentialResponse) => {
    try {
      setLoading(true)
      
      // Backend'e Google token'ı gönder
      const response = await authAPI.googleLogin({
        token: credentialResponse.credential
      })
      
      const { access_token, user } = response.data
      
      // Token'ı localStorage'a kaydet
      localStorage.setItem('token', access_token)
      localStorage.setItem('user', JSON.stringify(user))
      
      // Auth context'i güncelle
      login(access_token, user)
      
      toast.success(`Hoş geldiniz, ${user.name}!`)
      navigate('/dashboard')
    } catch (error) {
      console.error('Giriş hatası:', error)
      const errorMsg = error.response?.data?.detail || 'Giriş yapılırken hata oluştu'
      toast.error(errorMsg)
    } finally {
      setLoading(false)
    }
  }

  const handleGoogleError = () => {
    toast.error('Google ile giriş başarısız oldu')
  }

  return (
    <div className="min-h-screen bg-gradient-to-br from-primary-500 to-primary-700 flex items-center justify-center px-4">
      <div className="max-w-md w-full">
        {/* Login Card */}
        <div className="bg-white rounded-2xl shadow-2xl p-8">
          {/* Logo/Header */}
          <div className="text-center mb-8">
            <h1 className="text-3xl font-bold text-gray-900 mb-2">
              Sünger Optimizasyon
            </h1>
            <p className="text-gray-600">
              Gmail hesabınızla giriş yapın
            </p>
          </div>

          {/* Google Login Button */}
          <div className="mb-6">
            <GoogleLogin
              onSuccess={handleGoogleSuccess}
              onError={handleGoogleError}
              useOneTap
              text="signin_with"
              shape="rectangular"
              theme="outline"
              size="large"
              width="100%"
            />
          </div>

          {loading && (
            <div className="text-center">
              <div className="inline-block animate-spin rounded-full h-6 w-6 border-b-2 border-primary-600"></div>
              <p className="text-sm text-gray-600 mt-2">Giriş yapılıyor...</p>
            </div>
          )}

          {/* Info */}
          <div className="mt-6 p-4 bg-blue-50 rounded-lg">
            <p className="text-sm text-blue-800">
              <strong>💡 Bilgi:</strong> Sistem sadece Gmail hesapları ile giriş yapılmasına izin verir.
            </p>
          </div>
        </div>

        {/* Footer */}
        <p className="text-center text-white mt-6 text-sm">
          © 2025 Sünger Optimizasyon. Tüm hakları saklıdır.
        </p>
      </div>
    </div>
  )
}

