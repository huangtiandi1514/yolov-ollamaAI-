# -*- coding: utf-8 -*-
"""后端服务入口。

用法：
    python run.py

启动后可通过浏览器访问 http://127.0.0.1:5001/robot 打开机器人控制台。
"""
import socket

from app import create_app
from robot_inspection.api.routes import register_robot_module

app = create_app()
register_robot_module(app)


def _print_lan_addresses(port: int) -> None:
    """打印本机所有局域网 IPv4 地址，方便手机连接。"""
    try:
        hostname = socket.gethostname()
        seen = set()
        for info in socket.getaddrinfo(hostname, None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in seen:
                seen.add(ip)
                print(f"   局域网访问：http://{ip}:{port}")
                print(f"   机器人控制台：http://{ip}:{port}/robot")
    except Exception:
        pass


if __name__ == "__main__":
    from config import Config

    print()
    print("=" * 56)
    print("  玉米病害智能检测系统 · 后端服务")
    print(f"  本机访问：http://127.0.0.1:{Config.PORT}")
    print(f"  机器人控制台：http://127.0.0.1:{Config.PORT}/robot")
    _print_lan_addresses(Config.PORT)
    print("=" * 56)
    print()
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, threaded=True)
