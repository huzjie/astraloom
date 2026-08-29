# -*- coding: utf-8 -*-
"""调度器：编排 worker 池与任务分发。"""
from __future__ import annotations

from concurrent.futures import ThreadPoolExecutor, as_completed
from typing import Callable, List, Optional

from ..schema import Task
from .queue import PersistentQueue
from .worker import Worker


class Scheduler:
    """任务调度器：既支持即时并发执行，也支持持久队列后台消费。"""

    def __init__(self, queue: Optional[PersistentQueue] = None,
                 max_workers: int = 4) -> None:
        self.queue = queue
        self.max_workers = max_workers

    def run_immediate(self, tasks: List[Task], executor: Callable[[Task], str]) -> List:
        """并发执行一组任务，返回结果。"""
        results = [None] * len(tasks)
        with ThreadPoolExecutor(max_workers=self.max_workers) as ex:
            futs = {ex.submit(executor, t): i for i, t in enumerate(tasks)}
            for fut in as_completed(futs):
                results[futs[fut]] = fut.result()
        return results

    def enqueue(self, tasks: List[Task]) -> int:
        if self.queue is None:
            raise ValueError("scheduler has no persistent queue")
        for t in tasks:
            self.queue.push(t)
        return len(tasks)

    def start_workers(self, executor: Callable[[Task], str], count: int = 1) -> List[Worker]:
        if self.queue is None:
            raise ValueError("scheduler has no persistent queue")
        return [Worker(self.queue, executor).start() for _ in range(count)]
