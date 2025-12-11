import { BrowserRouter as Router, Routes, Route, Navigate } from 'react-router-dom'
import { GoogleOAuthProvider } from '@react-oauth/google'
import { AuthProvider } from './contexts/AuthContext'
import ProtectedRoute from './components/ProtectedRoute'
import Layout from './components/Layout'
import Login from './pages/Login'
import Dashboard from './pages/Dashboard'
import Orders from './pages/Orders'
import OrderUpload from './pages/OrderUpload'
import Products from './pages/Products'
import ProductUpload from './pages/ProductUpload'
import Stock from './pages/Stock'
import StockUpload from './pages/StockUpload'
import UploadHistory from './pages/UploadHistory'
import Optimization from './pages/Optimization'
import CuttingPlans from './pages/CuttingPlans'
import Reports from './pages/Reports'

// Google Client ID - Environment variable'dan al veya buraya ekle
const GOOGLE_CLIENT_ID = import.meta.env.VITE_GOOGLE_CLIENT_ID || ''

function App() {
  return (
    <GoogleOAuthProvider clientId={GOOGLE_CLIENT_ID}>
      <AuthProvider>
        <Router>
          <Routes>
            {/* Public Routes */}
            <Route path="/login" element={<Login />} />
            
            {/* Protected Routes */}
            <Route
              path="/"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Navigate to="/dashboard" replace />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/dashboard"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Dashboard />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/orders"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Orders />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/orders/upload"
              element={
                <ProtectedRoute>
                  <Layout>
                    <OrderUpload />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/products"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Products />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/products/upload"
              element={
                <ProtectedRoute>
                  <Layout>
                    <ProductUpload />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/stock"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Stock />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/stock/upload"
              element={
                <ProtectedRoute>
                  <Layout>
                    <StockUpload />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/optimization"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Optimization />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/cutting-plans"
              element={
                <ProtectedRoute>
                  <Layout>
                    <CuttingPlans />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/reports"
              element={
                <ProtectedRoute>
                  <Layout>
                    <Reports />
                  </Layout>
                </ProtectedRoute>
              }
            />
            <Route
              path="/upload-history"
              element={
                <ProtectedRoute>
                  <Layout>
                    <UploadHistory />
                  </Layout>
                </ProtectedRoute>
              }
            />
          </Routes>
        </Router>
      </AuthProvider>
    </GoogleOAuthProvider>
  )
}

export default App

