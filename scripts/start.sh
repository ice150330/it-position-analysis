#!/bin/bash
# 一键启动脚本 - 生产模式

echo "🚀 启动 IT岗位招聘数据分析平台..."

# 切换到项目根目录（脚本位于 scripts/）
cd "$(dirname "$0")/.."

# 检查Python环境
if ! command -v python3 &> /dev/null; then
    echo "❌ 未找到 Python3，请先安装"
    exit 1
fi

# 检查后端依赖
echo "📦 检查后端依赖..."
cd backend
python3 -c "import fastapi, uvicorn, pandas" 2>/dev/null || {
    echo "正在安装依赖..."
    pip install --break-system-packages -q pandas numpy fastapi uvicorn pydantic python-multipart 2>/dev/null || pip install -q pandas numpy fastapi uvicorn pydantic python-multipart
}

cd ..

# 检查数据库
echo "🗄️ 检查数据库..."
if [ ! -f "backend/database/jobs.db" ]; then
    echo "初始化数据库..."
    python3 scripts/init_db.py
fi

# 检查前端构建
echo "🎨 检查前端构建..."
if [ ! -d "frontend/dist" ]; then
    echo "构建前端..."
    cd frontend
    npm install 2>/dev/null
    npm run build 2>/dev/null
    cd ..
fi

# 启动服务
echo ""
echo "🔥 启动服务..."
echo "   访问地址: http://localhost:8000"
echo "   API文档: http://localhost:8000/docs"
echo ""
echo "按 Ctrl+C 停止服务"
echo ""

cd backend
python3 -m uvicorn app.main:app --host 0.0.0.0 --port 8000
