#!/bin/bash
echo "========================================"
echo "TÜM PROJE BAŞLATILIYOR..."
echo "========================================"
echo ""
echo "Backend ve Frontend ayrı terminalerde başlatılacak..."
echo ""

# Backend'i arka planda başlat
cd backend
python main.py &
BACKEND_PID=$!
cd ..

# Frontend'i başlat
cd frontend
npm run dev &
FRONTEND_PID=$!
cd ..

echo ""
echo "Her iki servis de başlatıldı!"
echo "Backend: http://localhost:8000"
echo "Frontend: http://localhost:3000"
echo ""
echo "Durdurmak için Ctrl+C"
echo ""

# Process'leri bekle
wait

