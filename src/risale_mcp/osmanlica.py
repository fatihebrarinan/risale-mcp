"""Osmanlıca ciltler yer listelerinde (B16 gece turları, Tur 10–18).

Osmanlıca ciltler (`osmanlica` grubu, dil `os`) Türkçe metnin Envar baskısındaki tekrarıdır, Türkçe kimliklerle
eşlenmez. Bir hadisin ya da âyetin Risale'deki yerleri sayılırken yer sayılmazlar, kaç tekrar oldukları ayrıca
söylenir (eklenti "dört yerde" diyordu, iki yerdi). Yerlerin hepsi Osmanlıca ciltteyse yerler onlardır: tekrarı
oldukları Türkçe yer yoktur, atılırsa hadis ya da âyet Risale'de geçmiyor görünür (Tur 16'nın gerilemesi).

Bütün Osmanlıca eserlerin kimliği "-osmanlica" ile biter (`sozler-osmanlica/011/c001`). Veritabanı sorgusunda aynı
süzgeç `Library._ottoman_filter`'dır (find_ayah, get_ayah).
"""
from __future__ import annotations

from collections.abc import Callable, Iterable
from typing import TypeVar

T = TypeVar("T")

MARK = "-osmanlica/"


def is_ottoman(sentence_id: str) -> bool:
    """Cümle (ya da bölüm) kimliği Osmanlıca ciltte mi."""
    return MARK in sentence_id


def split(items: Iterable[T], key: Callable[[T], str] = str) -> tuple[list[T], int, bool]:
    """Yerler, Osmanlıca tekrar sayısı ve yerlerin yalnız Osmanlıca ciltte olup olmadığı.

    Türkçe yer varsa yerler onlardır, Osmanlıcalar tekrar sayılır; yoksa bütün yerler kalır, tekrar 0'dır.
    `key` öğeden cümle kimliğini verir."""
    items = list(items)
    turkish = [item for item in items if not is_ottoman(key(item))]
    if turkish:
        return turkish, len(items) - len(turkish), False
    return items, 0, bool(items)
