"""
启动脚本 - 同时运行Flask和FastAPI服务
"""
import subprocess
import sys
import os
import signal
import time

def run_flask():
    """启动Flask应用"""
    os.environ['FLASK_ENV'] = 'production'
    subprocess.run([sys.executable, 'run.py'])

def run_fastapi():
    """启动FastAPI应用"""
    subprocess.run([sys.executable, 'api_run.py'])

def main():
    """主函数"""
    processes = []

    try:
        # 启动Flask服务
        flask_process = subprocess.Popen([sys.executable, 'run.py'])
        processes.append(flask_process)
        print(f"Flask服务已启动 (PID: {flask_process.pid})")

        # 启动FastAPI服务
        fastapi_process = subprocess.Popen([sys.executable, 'api_run.py'])
        processes.append(fastapi_process)
        print(f"FastAPI服务已启动 (PID: {fastapi_process.pid})")

        print("\n所有服务已启动:")
        print("- Flask应用: http://localhost:5000")
        print("- FastAPI文档: http://localhost:8000/docs")

        # 等待所有进程
        for process in processes:
            process.wait()

    except KeyboardInterrupt:
        print("\n正在停止所有服务...")
        for process in processes:
            process.terminate()
            process.wait()
        print("所有服务已停止")

if __name__ == '__main__':
    main()
