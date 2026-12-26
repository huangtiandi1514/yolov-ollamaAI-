from __future__ import annotations

import logging
import os
import socket
import subprocess
import sys
import time
from dataclasses import dataclass
from pathlib import Path

from .config import ServiceConfig
from .health_check import http_ok, wait_healthy

@dataclass
class ManagedService:
    config: ServiceConfig
    process: subprocess.Popen | None = None
    owned: bool = False

class ProcessManager:
    def __init__(self, services: list[ServiceConfig], log_dir: Path):
        self.services = [ManagedService(s) for s in services if s.enabled]
        self.log_dir = log_dir
        self.log_dir.mkdir(parents=True, exist_ok=True)
        self.logger = logging.getLogger("backend_manager")

    @staticmethod
    def _port_open(host: str, port: int) -> bool:
        try:
            with socket.create_connection((host, port), timeout=0.5):
                return True
        except OSError:
            return False

    def start_one(self, service: ManagedService) -> bool:
        cfg = service.config
        url = cfg.health_url.format(host=cfg.host, port=cfg.port)
        ok, details = http_ok(url)
        if ok:
            self.logger.info("%s 已在运行且健康（%s）；跳过启动，不接管其生命周期", cfg.name, details)
            return True
        if self._port_open(cfg.host, cfg.port):
            self.logger.error("%s 端口 %s 已被占用，但健康检查失败；不会终止占用者", cfg.name, cfg.port)
            return False
        if not cfg.cwd.is_dir():
            self.logger.error("%s 工作目录不存在：%s", cfg.name, cfg.cwd)
            return False
        if not cfg.python.is_file():
            self.logger.error("%s Python 解释器不存在：%s", cfg.name, cfg.python)
            return False
        if not (cfg.cwd / cfg.script).is_file():
            self.logger.error("%s 启动脚本不存在：%s", cfg.name, cfg.cwd / cfg.script)
            return False

        output = (self.log_dir / f"{cfg.name}.log").open("a", encoding="utf-8", buffering=1)
        kwargs = {"cwd": str(cfg.cwd), "stdin": subprocess.DEVNULL,
                  "stdout": output, "stderr": subprocess.STDOUT, "shell": False}
        if os.name == "nt":
            kwargs["creationflags"] = subprocess.CREATE_NEW_PROCESS_GROUP
        else:
            kwargs["start_new_session"] = True
        try:
            service.process = subprocess.Popen([str(cfg.python), cfg.script], **kwargs)
            service.owned = True
            output.close()
        except Exception:
            output.close()
            self.logger.exception("启动 %s 失败", cfg.name)
            return False

        self.logger.info("已启动 %s，PID=%s，端口=%s", cfg.name, service.process.pid, cfg.port)
        ok, detail = wait_healthy(url, cfg.startup_timeout, lambda: service.process.poll() is None)
        if not ok:
            self.logger.error("%s 启动异常：%s；详见 logs/%s.log", cfg.name, detail, cfg.name)
            return False
        self.logger.info("%s 健康检查通过：%s", cfg.name, detail)
        return True

    def start_all(self) -> bool:
        success = True
        for service in self.services:
            if not self.start_one(service):
                success = False
                break
        if not success:
            self.stop_owned()
        return success

    def monitor_tick(self) -> None:
        for service in self.services:
            if service.owned and service.process and service.process.poll() is not None:
                self.logger.error("%s 已退出，exit_code=%s", service.config.name, service.process.returncode)
                raise RuntimeError(f"{service.config.name} 进程异常退出")
        time.sleep(1)

    def stop_owned(self) -> None:
        owned = [s for s in self.services if s.owned and s.process and s.process.poll() is None]
        for service in reversed(owned):
            self.logger.info("正在停止 %s（PID=%s）", service.config.name, service.process.pid)
            service.process.terminate()
        for service in reversed(owned):
            try:
                service.process.wait(timeout=8)
                self.logger.info("%s 已正常退出", service.config.name)
            except subprocess.TimeoutExpired:
                self.logger.warning("%s 未在 8 秒内退出，只结束本次启动的 PID=%s", service.config.name, service.process.pid)
                service.process.kill()
                service.process.wait()

