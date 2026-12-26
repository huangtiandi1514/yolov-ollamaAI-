# -*- coding: utf-8 -*-
"""兼容启动入口；组合服务统一由 run.py 装配。"""
import socket

from config import Config
from run import app


def _print_lan_addresses(port):
    try:
        seen = set()
        for info in socket.getaddrinfo(socket.gethostname(), None, socket.AF_INET):
            ip = info[4][0]
            if not ip.startswith("127.") and ip not in seen:
                seen.add(ip)
                print(f"局域网访问：http://{ip}:{port}/robot")
    except Exception:
        pass


if __name__ == "__main__":
    print(f"玉米 AI 综合服务：http://127.0.0.1:{Config.PORT}")
    print(f"机器人控制台：http://127.0.0.1:{Config.PORT}/robot")
    _print_lan_addresses(Config.PORT)
    app.run(host=Config.HOST, port=Config.PORT, debug=Config.DEBUG, threaded=True)
