# -*- coding: utf-8 -*-
"""轻量指标库（纯标准库，Prometheus 文本导出）。"""
from __future__ import annotations

import threading
from collections import defaultdict
from typing import Dict, List


class Counter:
    def __init__(self, name: str, help_text: str = "", labels: Dict[str, str] = None) -> None:
        self.name = name
        self.help = help_text
        self.labels = labels or {}
        self.value = 0

    def inc(self, n: float = 1) -> None:
        self.value += n


class Gauge:
    def __init__(self, name: str, help_text: str = "", labels: Dict[str, str] = None) -> None:
        self.name = name
        self.help = help_text
        self.labels = labels or {}
        self.value = 0.0

    def set(self, v: float) -> None:
        self.value = v

    def inc(self, n: float = 1) -> None:
        self.value += n

    def dec(self, n: float = 1) -> None:
        self.value -= n


class Histogram:
    def __init__(self, name: str, buckets: List[float] = None,
                 help_text: str = "", labels: Dict[str, str] = None) -> None:
        self.name = name
        self.help = help_text
        self.labels = labels or {}
        self.buckets = buckets or [0.005, 0.01, 0.025, 0.05, 0.1, 0.25, 0.5, 1.0, 2.5, 5.0, 10.0]
        self.counts: Dict[float, int] = defaultdict(int)
        self.sum = 0.0
        self.count = 0

    def observe(self, v: float) -> None:
        self.sum += v
        self.count += 1
        for b in self.buckets:
            if v <= b:
                self.counts[b] += 1


class MetricsRegistry:
    """指标注册表，可导出 Prometheus 文本格式。"""

    def __init__(self) -> None:
        self._lock = threading.Lock()
        self._metrics: Dict[str, object] = {}

    def counter(self, name: str, help_text: str = "", labels: Dict[str, str] = None) -> Counter:
        with self._lock:
            m = self._metrics.get(name)
            if m is None:
                m = Counter(name, help_text, labels)
                self._metrics[name] = m
            return m

    def gauge(self, name: str, help_text: str = "", labels: Dict[str, str] = None) -> Gauge:
        with self._lock:
            m = self._metrics.get(name)
            if m is None:
                m = Gauge(name, help_text, labels)
                self._metrics[name] = m
            return m

    def histogram(self, name: str, buckets: List[float] = None,
                  help_text: str = "", labels: Dict[str, str] = None) -> Histogram:
        with self._lock:
            m = self._metrics.get(name)
            if m is None:
                m = Histogram(name, buckets, help_text, labels)
                self._metrics[name] = m
            return m

    def render_prometheus(self) -> str:
        lines = []
        for m in self._metrics.values():
            if isinstance(m, Counter):
                lines.append(f"# TYPE {m.name} counter")
                lines.append(f"{m.name} {m.value}")
            elif isinstance(m, Gauge):
                lines.append(f"# TYPE {m.name} gauge")
                lines.append(f"{m.name} {m.value}")
            elif isinstance(m, Histogram):
                lines.append(f"# TYPE {m.name} histogram")
                cum = 0
                for b in m.buckets:
                    cum += m.counts.get(b, 0)
                    lines.append(f'{m.name}_bucket{{le="{b}"}} {cum}')
                lines.append(f"{m.name}_bucket{{le=\"+Inf\"}} {m.count}")
                lines.append(f"{m.name}_sum {m.sum}")
                lines.append(f"{m.name}_count {m.count}")
        return "\n".join(lines) + "\n"
