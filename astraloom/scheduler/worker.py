# -*- coding: utf-8 -*-
"""后台 worker：从持久队列拉取任务并执行。"""
from __future__ import annotations

import threading
import time
from typing import Callable, Optional

from ..errors import QueueEmpty
from ..schema import Task
from .queue import PersistentQueue


class Worker:
    """单线程 worker 循环，可被多实例并发消费同一持久队列。"""

    def __init__(self, queue: PersistentQueue, executor: Callable[[Task], str],
                 poll_interval_s: float = 1.0, retry_on_error: bool = True) -> None:
        self.queue = queue
        self.executor = executor
        self.poll_interval_s = poll_interval_s
        self.retry_on_error = retry_on_error
        self._stop = threading.Event()
        self._thread: Optional[threading.Thread] = None
        self.processed = 0

    def start(self) -> "Worker":
        self._thread = threading.Thread(target=self._loop, daemon=True)
        self._thread.start()
        return self

    def stop(self) -> None:
        self._stop.set()
        if self._thread:
            self._thread.join(timeout=5)

    def _loop(self) -> None:
        while not self._stop.is_set():
            try:
                task = self.queue.pop()
            except QueueEmpty:
                time.sleep(self.poll_interval_s)
                continue
            try:
                result = self.executor(task)
                self.queue.complete(task.task_id, result)
            except Exception:  # noqa: BLE001
                self.queue.fail(task.task_id)
            self.processed += 1
