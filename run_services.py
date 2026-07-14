# 五音疗愈系统 - 后台服务管理器 (Python版)
# 用于保持后端服务持续运行
import subprocess
import time
import os
import signal
import sys

BACKEND_DIR = r"C:\Users\23200\WorkBuddy\2026-07-13-18-06-30\wuyin-healing\backend"
FRONTEND_DIR = r"C:\Users\23200\WorkBuddy\2026-07-13-18-06-30\wuyin-healing\frontend"
PYTHON = r"C:\Users\23200\AppData\Local\Programs\Python\Python313\python.exe"
NODE = r"C:\Program Files\nodejs\node.exe"

def start_backend():
    print("[后端] 启动中...")
    return subprocess.Popen(
        [PYTHON, "-m", "uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"],
        cwd=BACKEND_DIR,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
    )

def start_frontend():
    print("[前端] 启动中...")
    return subprocess.Popen(
        [NODE, "node_modules/vite/bin/vite.js", "--port", "5173", "--host", "0.0.0.0"],
        cwd=FRONTEND_DIR,
        creationflags=subprocess.CREATE_NEW_PROCESS_GROUP
    )

def monitor(p, name):
    if p.poll() is not None:
        print(f"[{name}] ⚠️ 进程已退出，code={p.returncode}，自动重启...")
        return False
    return True

if __name__ == "__main__":
    backend = start_backend()
    time.sleep(3)
    frontend = start_frontend()
    time.sleep(2)

    print("\n=== 服务已启动 ===")
    print("前端: http://localhost:5173/")
    print("后端: http://localhost:8000/")
    print("API文档: http://localhost:8000/docs")
    print("\n按 Ctrl+C 停止所有服务\n")

    try:
        while True:
            time.sleep(5)
            if not monitor(backend, "后端"):
                backend = start_backend()
            if not monitor(frontend, "前端"):
                frontend = start_frontend()
    except KeyboardInterrupt:
        print("\n正在停止服务...")
        backend.terminate()
        frontend.terminate()
        try:
            backend.wait(timeout=5)
            frontend.wait(timeout=5)
        except:
            backend.kill()
            frontend.kill()
        print("已停止")
