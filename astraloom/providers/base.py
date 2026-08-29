# -*- coding: utf-8 -*-
"""Provider 基类与标准库 HTTP 工具。"""
from __future__ import annotations

import json
import time
import urllib.error
import urllib.request
from typing import Any, Dict, List, Optional

from ..errors import ProviderError, RateLimitError


class Provider:
    """LLM Provider 基类。"""

    name = "base"

    def __init__(self, api_key: str = "", base_url: str = "", model: str = "",
                 timeout: float = 60, max_retries: int = 2) -> None:
        self.api_key = api_key
        self.base_url = base_url
        self.model = model
        self.timeout = timeout
        self.max_retries = max_retries

    def chat(self, messages: List[Dict[str, str]], **kwargs) -> str:
        raise NotImplementedError

    def complete(self, prompt: str, **kwargs) -> str:
        return self.chat([{"role": "user", "content": prompt}], **kwargs)

    # ---- HTTP 工具 ----
    def _http_json(self, url: str, payload: Dict, headers: Dict[str, str],
                   method: str = "POST") -> Dict[str, Any]:
        data = json.dumps(payload).encode("utf-8")
        last_err = None
        for attempt in range(self.max_retries + 1):
            req = urllib.request.Request(url, data=data, method=method)
            req.add_header("Content-Type", "application/json")
            for k, v in headers.items():
                req.add_header(k, v)
            try:
                with urllib.request.urlopen(req, timeout=self.timeout) as resp:
                    body = resp.read().decode("utf-8")
                    return json.loads(body) if body else {}
            except urllib.error.HTTPError as e:
                body = e.read().decode("utf-8", "replace")
                if e.code in (429,):
                    wait = min(2 ** attempt, 30)
                    time.sleep(wait)
                    last_err = RateLimitError(f"HTTP 429: {body[:200]}")
                    continue
                if e.code in (401, 403):
                    raise ProviderError(f"HTTP {e.code} auth error: {body[:200]}")
                if e.code in (500, 502, 503):
                    time.sleep(min(2 ** attempt, 15))
                    last_err = ProviderError(f"HTTP {e.code}: {body[:200]}")
                    continue
                raise ProviderError(f"HTTP {e.code}: {body[:300]}")
            except (urllib.error.URLError, TimeoutError) as e:
                last_err = ProviderError(str(e))
                time.sleep(min(2 ** attempt, 15))
        raise last_err if last_err else ProviderError("request failed")
