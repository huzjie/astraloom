# -*- coding: utf-8 -*-
"""W3C Trace Context 追踪（纯标准库）。"""
from __future__ import annotations

import random
import threading
from contextvars import ContextVar
from typing import Optional

_trace_id: ContextVar[Optional[str]] = ContextVar("trace_id", default=None)
_span_id: ContextVar[Optional[str]] = ContextVar("span_id", default=None)


def _hex(nbytes: int) -> str:
    return "".join(random.choice("0123456789abcdef") for _ in range(nbytes * 2))


class TraceContext:
    """当前请求的追踪上下文。"""

    def __init__(self, trace_id: Optional[str] = None, span_id: Optional[str] = None) -> None:
        self.trace_id = trace_id or _hex(16)
        self.span_id = span_id or _hex(8)

    def child(self) -> "TraceContext":
        return TraceContext(self.trace_id, _hex(8))

    def __enter__(self) -> "TraceContext":
        self._token_t = _trace_id.set(self.trace_id)
        self._token_s = _span_id.set(self.span_id)
        return self

    def __exit__(self, *exc) -> None:
        _trace_id.reset(self._token_t)
        _span_id.reset(self._token_s)

    def as_dict(self) -> dict:
        return {"trace_id": self.trace_id, "span_id": self.span_id}


tracer = TraceContext()
