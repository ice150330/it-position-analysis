#!/usr/bin/env python3
"""
一键启动前后端服务
"""
import subprocess
import sys
import os
import time
import signal

processes = []

def cleanup(signum=None, frame=None):
    print("\n[shutdown] 正在关闭所有服务...")
    for proc in processes:
        try:
            proc.terminate()
            proc.wait(timeout=3)
        except:
            proc.kill()
    print("[shutdown] 所有服务已关闭")
    sys.exit(0)

signal.signal(signal.SIGINT, cleanup)
signal.signal(signal.SIGTERM, cleanup)

if __name__ == "__main__":
    print("=" * 60)
    print("  IT岗位招聘数据分析平台 — 一键启动")
    print("=" * 60)

    # 启动后端（脚本位于 scripts/，项目根在上一级）
    script_dir = os.path.dirname(os.path.abspath(__file__))
    project_root = os.path.dirname(script_dir)
    backend_proc = subprocess.Popen(
        [sys.executable, os.path.join(script_dir, "run.py"),
         "--host", "0.0.0.0", "--port", "8000", "--no-reload"],
        cwd=project_root,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
    )
    processes.append(backend_proc)
    print("[1/2] 后端启动中... (PID: {})".format(backend_proc.pid))

    # 启动前端
    frontend_dir = os.path.join(project_root, "frontend")
    frontend_proc = subprocess.Popen(
        ["npx", "vite", "--host", "0.0.0.0", "--port", "5173"],
        cwd=frontend_dir,
        stdout=subprocess.PIPE,
        stderr=subprocess.STDOUT,
        text=True,
        bufsize=1,
        shell=True,
    )
    processes.append(frontend_proc)
    print("[2/2] 前端启动中... (PID: {})".format(frontend_proc.pid))

    time.sleep(5)
    print("\n" + "=" * 60)
    print("  服务已就绪")
    print("=" * 60)
    print("  前端开发: http://localhost:5173")
    print("  后端 API: http://localhost:8000")
    print("  API 文档: http://localhost:8000/docs")
    print("=" * 60)
    print("\n按 Ctrl+C 停止所有服务\n")

    # 实时输出日志
    import select
    while True:
        for proc in processes:
            if proc.poll() is not None:
                print(f"[warning] 进程 {proc.pid} 已退出，代码: {proc.returncode}")
                cleanup()
        time.sleep(0.5)
