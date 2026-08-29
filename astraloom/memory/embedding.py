# -*- coding: utf-8 -*-
"""零依赖文本向量化：字符 n-gram 哈希 bag-of-words。

不追求语义精度，只为在无第三方依赖下提供可用的相似度检索能力。
"""
from __future__ import annotations

import hashlib
import math
import re
from typing import Dict, List, Tuple

_TOKEN_RE = re.compile(r"[\w\u4e00-\u9fff]+")


def tokenize(text: str, n: int = 2) -> List[str]:
    """分词 + 字符 n-gram。"""
    toks = _TOKEN_RE.findall(text.lower())
    grams = []
    for tok in toks:
        if len(tok) <= n:
            grams.append(tok)
        else:
            grams.extend(tok[i:i + n] for i in range(len(tok) - n + 1))
    return grams or toks


class HasherEmbedder:
    """把文本映射为固定维度的稀疏向量。"""

    def __init__(self, dim: int = 64) -> None:
        self.dim = dim

    def embed(self, text: str) -> Dict[int, float]:
        vec: Dict[int, float] = {}
        for gram in tokenize(text):
            h = int(hashlib.md5(gram.encode("utf-8")).hexdigest(), 16)
            idx = h % self.dim
            sign = 1.0 if (h >> 8) % 2 == 0 else -1.0
            vec[idx] = vec.get(idx, 0.0) + sign
        return vec

    def similarity(self, a: str, b: str) -> float:
        va, vb = self.embed(a), self.embed(b)
        dot = 0.0
        for k, v in va.items():
            dot += v * vb.get(k, 0.0)
        na = math.sqrt(sum(v * v for v in va.values())) or 1.0
        nb = math.sqrt(sum(v * v for v in vb.values())) or 1.0
        return dot / (na * nb)


class EmbeddingIndex:
    """基于内积的近邻索引，用于记忆检索。"""

    def __init__(self, dim: int = 64) -> None:
        self.embedder = HasherEmbedder(dim)
        self.entries: List[Tuple[str, Dict[int, float]]] = []

    def add(self, key: str, text: str) -> None:
        self.entries.append((key, self.embedder.embed(text)))

    def search(self, query: str, top_k: int = 5) -> List[Tuple[str, float]]:
        q = self.embedder.embed(query)
        scored = []
        for key, vec in self.entries:
            dot = sum(v * q.get(k, 0.0) for k, v in vec.items())
            scored.append((key, dot))
        scored.sort(key=lambda x: x[1], reverse=True)
        return scored[:top_k]
