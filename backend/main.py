"""
Sünger Kesim Optimizasyonu - FastAPI Backend
"""
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from config import APP_CONFIG, API_PREFIX

# Routers
from routers import (
    orders,
    products,
    optimization,
    cutting_plans,
    reports,
    dashboard,
    stock,
    auth,
    upload_history
)

# FastAPI uygulaması oluştur
app = FastAPI(
    title=APP_CONFIG['title'],
    version=APP_CONFIG['version'],
    description="Sünger kesim optimizasyonu için REST API"
)

# CORS middleware
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],  # Production'da spesifik domain'ler kullanın
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Router'ları ekle
app.include_router(auth.router, prefix=API_PREFIX)
app.include_router(dashboard.router, prefix=API_PREFIX)
app.include_router(orders.router, prefix=API_PREFIX)
app.include_router(products.router, prefix=API_PREFIX)
app.include_router(stock.router, prefix=API_PREFIX)
app.include_router(optimization.router, prefix=API_PREFIX)
app.include_router(cutting_plans.router, prefix=API_PREFIX)
app.include_router(reports.router, prefix=API_PREFIX)
app.include_router(upload_history.router, prefix=API_PREFIX)

@app.get("/")
async def root():
    """API kök endpoint"""
    return {
        "message": "Sünger Kesim Optimizasyonu API",
        "version": APP_CONFIG['version'],
        "docs": "/docs"
    }

@app.get("/health")
async def health_check():
    """Sağlık kontrolü"""
    try:
        from database import Database
        Database.execute_one("SELECT 1")
        return {"status": "healthy", "database": "connected"}
    except Exception as e:
        return {"status": "unhealthy", "error": str(e)}

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(
        "main:app",
        host="0.0.0.0",
        port=8000,
        reload=APP_CONFIG['debug']
    )

