from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import FileResponse
from pathlib import Path
from app.routers import analysis, data, mining, v2_core, v2_advanced, v3_advanced

app = FastAPI(
    title="IT岗位招聘数据分析平台",
    description="基于FastAPI的数据可视化后端服务",
    version="3.0.0"
)

# CORS配置
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# 注册路由
app.include_router(analysis.router, prefix="/api/v1/analysis", tags=["分析"])
app.include_router(data.router, prefix="/api/v1/data", tags=["数据"])
app.include_router(mining.router, tags=["数据挖掘"])
app.include_router(v2_core.router, tags=["v2.0核心API"])
app.include_router(v2_advanced.router, tags=["v2.0高级功能"])
app.include_router(v3_advanced.router, tags=["v3.0智能功能"])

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
