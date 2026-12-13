"""Aşama 8: anlamsal arama (sunucunun çalışma anı).

Cümle vektörleri `embeddings.py` ile çıkarılır; burada yalnızca okunur. Sorgunun vektörü her aramada
sağlayıcıdan alınır (aynı sorgu bellekte önbelleğe alınır), benzerlik yerelde hesaplanır.

- Sonuçlar: sorguya anlamca en yakın cümleler (kosinüs benzerliği), eser ya da gruba göre süzülebilir.
- Bölümler: en yakın `POOL` cümle kendi bölümüne ve üst bölümlerine puan verir (her bölüme en çok
  `PER_SECTION` cümle); en yüksek puanlı bölümler konunun yoğunlaştığı yerlerdir. Değerlendirmede
  asıl işlendiği yeri cümlelerden daha iyi buldu.
- Vektörü olmayan cümleler (ayrıştırma sonrası değişmiş ya da yeni metin) aranmaz; sayıları
  `unindexed`'dadır. `embeddings build` ile tamamlanır.
"""

import sqlite3
from collections import defaultdict
from dataclasses import dataclass
from functools import lru_cache
from pathlib import Path

import numpy as np

from risale_mcp import embeddings

POOL = 300           # bölüm puanına katılan en yakın cümle sayısı
PER_SECTION = 5      # bir bölüme puan verebilecek en çok cümle
SECTIONS = 5         # sonuçta gösterilen bölüm sayısı
_IN_CHUNK = 900      # bir `IN (…)` sorgusunda en çok kimlik


class SemanticUnavailable(RuntimeError):
    pass


@dataclass(frozen=True)
class Hit:
    sentence_id: str
    node_id: str
    work: str
    score: float


@dataclass(frozen=True)
class SectionHit:
    node_id: str
    score: float
    matches: int


@lru_cache(maxsize=512)
def _query_vector(model_name: str, query: str) -> np.ndarray:
    return embeddings.embed_query(embeddings.MODELS[model_name], query)


class SemanticIndex:
    """Bir veritabanı bağlantısı için vektör deposu ile cümleler arasındaki eşleme.

    Bellek (B12, 2026-12-14): cümle başına yalnız numpy dizileri durur: veritabanındaki `seq`'i, vektörün satırı ve
    eserin numarası. Cümle ve bölüm kimlikleri yalnız sonuçta gösterilecek cümleler için, kurulduğu bağlantıdan okunur
    (`seq` o veritabanında geçerlidir; veritabanı yenilenince `Library` dizini de yeniler). Anahtarlar metin bellekte
    biriktirilmeden çıkarılır (`embeddings.sentence_keys`), anahtar → satır eşlemesi numpy ile yapılır ve atılır.
    Tefsirde dizinin tuttuğu bellek ≈1,6 GB'tan ≈0,5 GB'a indi (vektörler 405 MB); sonuç ve sıra aynıdır
    (`tool_snapshot`, `search_eval` ve eski dizinle yan yana karşılaştırma)."""

    def __init__(self, conn: sqlite3.Connection, model_name: str = embeddings.SEARCH_MODEL,
                 directory: Path | None = None) -> None:
        self.model = embeddings.MODELS[model_name]
        variant = "context" if self.model.contextual else "sentence"
        self.store = embeddings.VectorStore(self.model.name, variant, directory, lookup=False)
        if not self.store.keys:
            raise SemanticUnavailable(f"no vectors for {self.model.name}")
        self.conn = conn
        keys = np.array(self.store.keys, dtype="S")
        self.store.keys = []                         # yalnız eşlemede gerekir
        order = np.argsort(keys, kind="stable")
        keys = keys[order]
        seqs, rows, works = [], [], []
        self.work_names: list[str] = []
        code: dict[str, int] = {}
        self.unindexed = 0
        batch: list[tuple[int, str, str]] = []

        def resolve() -> None:
            wanted = np.array([key for _, _, key in batch], dtype="S")
            # aynı anahtar iki kez varsa sonuncusu (eski sözlük `{k: i}` gibi)
            at = np.searchsorted(keys, wanted, side="right") - 1
            found = (at >= 0) & (keys[np.maximum(at, 0)] == wanted)
            self.unindexed += int(len(batch) - found.sum())
            for (seq, work, _), ok in zip(batch, found):
                if ok:
                    seqs.append(seq)
                    works.append(code.setdefault(work, len(code)))
            rows.append(order[at[found]].astype(np.int32))
            batch.clear()

        for item in embeddings.sentence_keys(conn, variant):
            batch.append(item)
            if len(batch) >= embeddings.KEY_CHUNK:
                resolve()
        if batch:
            resolve()
        self.work_names = list(code)
        self.seqs = np.array(seqs, dtype=np.int64)    # artan sırada (kitap sırası)
        self.rows = np.concatenate(rows) if rows else np.zeros(0, dtype=np.int32)
        self.works = np.array(works, dtype=np.uint16)
        self.parent = {n: (p, d) for n, p, d in conn.execute("SELECT id, parent_id, depth FROM nodes")}

    def search(self, query: str, works: set[str] | None = None, limit: int = 10,
               offset: int = 0, extra: set[str] | None = None) -> tuple[list[Hit], list[SectionHit]]:
        """En yakın cümleler (`offset`ten itibaren `limit` tane) ve konunun yoğunlaştığı bölümler. `extra`: `works`
        dışından da aranacak cümle kimlikleri (mecmuanın ana ciltteki cümleleri)."""
        scores = self.store.scores(self.query_vector(query))[self.rows]
        if works:
            codes = [i for i, w in enumerate(self.work_names) if w in works]
            candidates = np.flatnonzero(np.isin(self.works, codes))
        else:
            candidates = np.arange(len(scores))
        if works and extra:
            more = self._positions(list(extra))
            candidates = np.union1d(candidates, more.astype(candidates.dtype))
        wanted = min(len(candidates), max(offset + limit, POOL))
        top = candidates[np.argpartition(-scores[candidates], wanted - 1)[:wanted]] if wanted else candidates[:0]
        top = top[np.argsort(-scores[top])]
        ids = self._ids(self.seqs[top].tolist())
        hits = [Hit(*ids[seq], self.work_names[w], float(score))
                for seq, w, score in zip(self.seqs[top].tolist(), self.works[top].tolist(), scores[top])]
        return hits[offset:offset + limit], self._sections(hits[:POOL])

    def _ids(self, seqs: list[int]) -> dict[int, tuple[str, str]]:
        """`seq` → (cümle, bölüm), kurulduğu veritabanından."""
        out = {}
        for i in range(0, len(seqs), _IN_CHUNK):
            chunk = seqs[i:i + _IN_CHUNK]
            for r in self.conn.execute(f"SELECT seq, id, node_id FROM sentences WHERE seq IN ({','.join('?' * len(chunk))})",
                                       chunk):
                out[r[0]] = (r[1], r[2])
        return out

    def _positions(self, sentence_ids: list[str]) -> np.ndarray:
        """Dizinde olan cümlelerin sırası (dizinde olmayanlar atlanır)."""
        found = []
        for i in range(0, len(sentence_ids), _IN_CHUNK):
            chunk = sentence_ids[i:i + _IN_CHUNK]
            found += [r[0] for r in self.conn.execute(
                f"SELECT seq FROM sentences WHERE id IN ({','.join('?' * len(chunk))})", chunk)]
        seqs = np.array(found, dtype=np.int64)
        at = np.searchsorted(self.seqs, seqs)
        ok = at < len(self.seqs)
        ok[ok] = self.seqs[at[ok]] == seqs[ok]
        return at[ok]

    def query_vector(self, query: str) -> np.ndarray:
        return _query_vector(self.model.name, query)

    def _sections(self, hits: list[Hit]) -> list[SectionHit]:
        score, count = defaultdict(float), defaultdict(int)
        for hit in hits:
            node = hit.node_id
            while node and self.parent[node][1] >= 1:      # eserin kendisi (kök) sayılmaz
                if count[node] < PER_SECTION:
                    score[node] += hit.score
                    count[node] += 1
                node = self.parent[node][0]
        best = sorted(score, key=lambda n: -score[n])[:SECTIONS]
        return [SectionHit(n, score[n], count[n]) for n in best]
