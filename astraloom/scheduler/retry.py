# -*- coding: utf-8 -*-
"""重试与退避策略。"""
from __future__ import annotations

import random
import time
from dataclasses import dataclass
from typing import Any, Callable, Optional


def exponential_backoff(attempt: int, base: float = 0.5, max_wait: float = 30.0,
                        jitter: bool = True) -> float:
    """指数退避 + 可选抖动。"""
    wait = min(base * (2 ** attempt), max_wait)
    if jitter:
        wait *= (0.5 + random.random())
    return wait


@dataclass
class RetryPolicy:
    """重试策略配置。"""
    max_retries: int = 3
    base_delay: float = 0.5
    max_delay: float = 30.0
    jitter: bool = True


class Retryable:
    """带重试的函数调用封装。"""

    def __init__(self, policy: Optional[RetryPolicy] = None) -> None:
        self.policy = policy or RetryPolicy()

    def call(self, fn: Callable[[], Any], on_retry: Optional[Callable] = None) -> Any:
        last_err = None
        for attempt in range(self.policy.max_retries + 1):
            try:
                return fn()
            except Exception as e:  # noqa: BLE001
                last_err = e
                if attempt >= self.policy.max_retries:
                    break
                delay = exponential_backoff(attempt, self.policy.base_delay,
                                            self.policy.max_delay, self.policy.jitter)
                if on_retry:
                    on_retry(attempt + 1, e)
                time.sleep(delay)
        raise last_err
