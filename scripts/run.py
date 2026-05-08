#!/usr/bin/env python3
"""
IT岗位招聘数据分析平台 — 一键启动脚本
启动后端 FastAPI 服务
"""
import sys
import os
import argparse
import uvicorn

# 确保 backend 目录在 Python 路径中（脚本位于 scripts/，向上一级找 backend）
BACKEND_DIR = os.path.join(os.path.dirname(os.path.dirname(os.path.abspath(__file__))), "backend")
if BACKEND_DIR not in sys.path:
    sys.path.insert(0, BACKEND_DIR)

def main():
    parser = argparse.ArgumentParser(description="启动 IT岗位招聘数据分析平台")
    parser.add_argument("--host", default="0.0.0.0", help="绑定主机地址 (默认: 0.0.0.0)")
    parser.add_argument("--port", type=int, default=8000, help="绑定端口 (默认: 8000)")
    parser.add_argument("--reload", action="store_true", default=True, help="启用热重载 (默认: 开启)")
    parser.add_argument("--no-reload", action="store_true", help="关闭热重载")
    parser.add_argument("--workers", type=int, default=1, help="工作进程数 (默认: 1)")
    args = parser.parse_args()

    reload = args.reload and not args.no_reload

    print("=" * 60)
    print("  IT岗位招聘数据分析平台")
    print("=" * 60)
    print(f"  后端地址: http://{args.host}:{args.port}")
    print(f"  API文档:  http://{args.host}:{args.port}/docs")
    print(f"  热重载:   {'开启' if reload else '关闭'}")
    print("=" * 60)
    print()

    uvicorn.run(
        "app.main:app",
        host=args.host,
        port=args.port,
        reload=reload,
        workers=args.workers if not reload else 1,
        log_level="info",
    )

if __name__ == "__main__":
    main()
