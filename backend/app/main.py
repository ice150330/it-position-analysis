from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from app.core import setup_exception_handlers
from app.api.v1 import analysis, data, filters, mining

app = FastAPI(
    title="IT岗位招聘数据分析平台",
    description="基于FastAPI的数据可视化后端服务",
    version="3.0.0"
)

# 注册统一异常处理
setup_exception_handlers(app)

# CORS配置
# 注意：allow_origins=["*"] 与 allow_credentials=True 互斥，浏览器会拒绝
# 这里关闭 credentials 以保留通配符 origin（公开 API 不需要凭据）
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=False,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册统一API路由
app.include_router(analysis.router)
app.include_router(data.router)
app.include_router(filters.router)
app.include_router(mining.router)

# 静态文件服务 - 生产环境
frontend_dist = Path(__file__).parent.parent.parent / "frontend" / "dist"
if frontend_dist.exists():
    app.mount("/assets", StaticFiles(directory=frontend_dist / "assets"), name="assets")

@app.get("/")
async def root():
    if frontend_dist.exists():
        return FileResponse(frontend_dist / "index.html")
    return {"message": "IT岗位招聘数据分析平台 API", "docs": "/docs"}

@app.get("/health")
async def health():
    return {"status": "ok"}

# 前端路由支持 - 排除API路径
@app.get("/{full_path:path}")
async def catch_all(full_path: str):
    # 如果是API请求，不处理
    if full_path.startswith("api/"):
        return {"message": "API endpoint not found", "docs": "/docs"}
    
    # 返回前端index.html让React Router处理
    if frontend_dist.exists():
        index_file = frontend_dist / "index.html"
        if index_file.exists():
            return FileResponse(index_file)
    return {"message": "API服务运行中", "docs": "/docs"}
