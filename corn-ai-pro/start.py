from __future__ import annotations

import logging
import os
import signal
import sys
from pathlib import Path

from backend_manager.config import ROOT, load_services
from backend_manager.logger import configure_logging
from backend_manager.process_manager import ProcessManager


def main() -> int:
    log_dir = ROOT / "logs"
    configure_logging(log_dir)
    logger = logging.getLogger("backend_manager")
    services = load_services()

    # corn-ai-pro 未提供独立 venv 时，使用启动器当前的 Python；可用环境变量覆盖。
    corn_python = os.environ.get("CORN_PYTHON", sys.executable)
    services = [
        type(s)(**{**s.__dict__, "python": Path(corn_python)}) if s.name == "corn_backend" else s
        for s in services
    ]
    manager = ProcessManager(services, log_dir)
    stopping = False

    def request_stop(_signum, _frame):
        nonlocal stopping
        stopping = True

    signal.signal(signal.SIGINT, request_stop)
    if hasattr(signal, "SIGTERM"):
        signal.signal(signal.SIGTERM, request_stop)

    logger.info("统一启动器开始；将启动配置中启用且未健康运行的后端")
    if not manager.start_all():
        logger.error("后端启动未完成；已清理本次启动的进程")
        return 1
    logger.info("后端启动完成。Ctrl+C 将关闭本次启动的服务")
    try:
        while not stopping:
            manager.monitor_tick()
    except KeyboardInterrupt:
        stopping = True
    except RuntimeError as exc:
        logger.error("运行监控发现异常：%s", exc)
        return_code = 1
    else:
        return_code = 0
    finally:
        manager.stop_owned()
        logger.info("统一关闭完成")
    return locals().get("return_code", 0)


if __name__ == "__main__":
    raise SystemExit(main())
