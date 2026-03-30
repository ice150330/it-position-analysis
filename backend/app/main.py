from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.routers import analysis, data

app = FastAPI(
    title="IT岗位招聘数据分析平台",
    description="基于FastAPI的数据可视化后端服务",
    version="1.0.0"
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

@app.get("/")
async def root():
    return {"message": "IT岗位招聘数据分析平台 API", "docs": "/docs"}

@app.get("/health")
async def health():
    return {"status": "ok"}
