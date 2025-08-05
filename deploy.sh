#!/bin/bash

# SEI Backend 部署腳本

set -e

echo "🚀 開始部署 SEI Backend..."

# 檢查環境變數檔案
if [ ! -f .env ]; then
    echo "❌ 錯誤：找不到 .env 檔案"
    echo "請確保已建立 .env 檔案並填入必要的 API 憑證"
    exit 1
fi

# 停止現有容器
echo "🛑 停止現有容器..."
docker-compose down

# 建立新的映像檔
echo "🔨 建立 Docker 映像檔..."
docker-compose build --no-cache

# 啟動服務
echo "🟢 啟動服務..."
docker-compose up -d

# 等待服務啟動
echo "⏳ 等待服務啟動..."
sleep 10

# 健康檢查
echo "🔍 檢查服務健康狀態..."
if curl -f http://localhost:8000/health > /dev/null 2>&1; then
    echo "✅ 服務成功啟動！"
    echo "📍 API 文件: http://localhost:8000/docs"
    echo "📊 健康檢查: http://localhost:8000/health"
else
    echo "❌ 服務啟動失敗，請檢查日誌："
    docker-compose logs
    exit 1
fi
