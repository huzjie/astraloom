"""记忆系统测试。"""
from astraloom.storage.memory import MemoryStore
from astraloom.memory.episodic import EpisodicMemory
from astraloom.memory.semantic import SemanticMemory
from astraloom.memory.embedding import HasherEmbedder


def test_episodic():
    store = MemoryStore()
    epi = EpisodicMemory(store)
    epi.record("g1", "executor", "完成任务A")
    assert len(epi.recall("g1")) == 1


def test_semantic_search():
    store = MemoryStore()
    sem = SemanticMemory(store)
    sem.store_fact("g1", "智能运维平台包含监控与告警")
    assert len(sem.keyword_search("监控")) == 1


def test_embedder_similarity():
    e = HasherEmbedder()
    assert e.similarity("智能运维", "智能运维") > 0.9
