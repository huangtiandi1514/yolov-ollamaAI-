from __future__ import annotations

import time
import urllib.error
import urllib.request


def http_ok(url: str, timeout: float = 1.5) -> tuple[bool, str]:
    try:
        request = urllib.request.Request(url, headers={"User-Agent": "corn-backend-manager/1.0"})
        with urllib.request.urlopen(request, timeout=timeout) as response:
            if 200 <= response.status < 400:
                return True, f"HTTP {response.status}"
            return False, f"HTTP {response.status}"
    except (urllib.error.URLError, TimeoutError, OSError) as exc:
        return False, str(exc)


def wait_healthy(url: str, timeout: int, alive) -> tuple[bool, str]:
    deadline = time.monotonic() + timeout
    last_error = "尚未响应"
    while time.monotonic() < deadline:
        if not alive():
            return False, "进程在健康检查通过前退出"
        ok, detail = http_ok(url)
        if ok:
            return True, detail
        last_error = detail
        time.sleep(0.5)
    return False, f"等待健康检查超时（{timeout}s）：{last_error}"
