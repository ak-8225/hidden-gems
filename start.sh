#!/bin/bash
set -e

echo "=========================================="
echo "  Hidden Gems - AI Discovery Platform"
echo "=========================================="
echo ""

cd "$(dirname "$0")/backend"

# 1. Create virtual environment if it doesn't exist
if [ ! -d "venv" ]; then
    echo "[1/4] Creating Python virtual environment..."
    python3 -m venv venv
else
    echo "[1/4] Virtual environment exists."
fi

# 2. Activate and install dependencies
echo "[2/4] Installing dependencies..."
source venv/bin/activate
pip install -q --upgrade pip
pip install -q -r requirements.txt

# 3. Initialize database with sample data
echo "[3/4] Initializing database..."
python init_db.py

# 4. Start the API server
echo "[4/4] Starting API server..."
echo ""
echo "=========================================="
echo "  API running at: http://localhost:8000"
echo "  Docs at:        http://localhost:8000/docs"
echo "  ReDoc at:       http://localhost:8000/redoc"
echo ""
echo "  Demo login:"
echo "    Email:    demo@hiddenGems.com"
echo "    Password: password123"
echo "=========================================="
echo ""

uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload
