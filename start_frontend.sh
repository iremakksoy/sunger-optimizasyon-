#!/bin/bash
echo "========================================"
echo "FRONTEND BAŞLATILIYOR..."
echo "========================================"
cd frontend
echo ""
echo "Node modülleri kontrol ediliyor..."
if [ ! -d "node_modules" ]; then
    echo "npm install çalıştırılıyor..."
    npm install
fi
echo ""
echo "Frontend başlatılıyor..."
echo ""
npm run dev

