#!/bin/bash
echo "========================================"
echo "BACKEND BAŞLATILIYOR..."
echo "========================================"
cd backend
echo ""
echo "Python paketleri kontrol ediliyor..."
pip install -r requirements.txt --quiet
echo ""
echo "Backend başlatılıyor..."
echo ""
python main.py

