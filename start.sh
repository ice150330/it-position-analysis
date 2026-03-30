#!/bin/bash
# 一键启动脚本

echo "🚀 启动 IT岗位招聘数据分析平台..."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装"
    exit 1
fi

# 安装后端依赖
echo "📦 安装后端依赖..."
cd backend
pip install -q -r requirements.txt

# 初始化数据库
echo "🗄️ 初始化数据库..."
cd ..
python3 scripts/init_db.py

# 启动后端服务
echo "🔥 启动后端服务 (http://localhost:8000)..."
cd backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000 --reload &
BACKEND_PID=$!

echo ""
echo "✅ 后端服务已启动!"
echo "📊 API文档: http://localhost:8000/docs"
echo "🔍 健康检查: http://localhost:8000/health"
echo ""
echo "按 Ctrl+C 停止服务"

# 等待中断
trap "kill $BACKEND_PID; exit" INT
wait
