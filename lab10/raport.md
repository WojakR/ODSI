# ODSI — Laboratorium 10 (Szyfrowanie równoległe)

**Imię i nazwisko:** Wojciech Regulski
**Nr indeksu:** 337612
**Język:** Python 3.14.2, `cryptography` 50.0.2, pula procesów `multiprocessing.Pool`
**GitHub:** https://github.com/WojakR/ODSI (katalog `lab10`)  **commit:** 6d9128b

Kod i komendy: `README.md`. Pełne wyjścia: `dowody.md`. AES-256, porcja 64 KiB, 4 pracowników.

## Zadanie 1 — ECB równolegle

| | wynik |
|---|---|
| pula 4 vs jedno wywołanie sekwencyjne | **identyczne** (16 porcji) |
| SHA-256 kryptogramu | `393bf238029cfbf8` |
| różne bloki 16 B | **32768** z 65536 |

**Wniosek:** w ECB każdy blok jest szyfrowany niezależnie tym samym kluczem, więc porcje można szyfrować w dowolnej kolejności i równolegle; ta sama niezależność sprawia, że równe bloki jawne dają równe bloki kryptogramu — 32768 różnych bloków ujawnia, że połowa danych się powtarza (tu druga połowa pliku jest kopią pierwszej).

## Zadanie 2 — CBC: równoległe deszyfrowanie

| | wynik |
|---|---|
| pula 4 (21 porcji) vs sekwencyjnie | **identyczne** |
| długość tekstu | **1359846 B** |
| SHA-256 tekstu | `829b2726e1c41c53` |
| ostatni wiersz | `Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.` |

**Wniosek:** szyfrowanie C_i = E(P_i ⊕ C_{i−1}) wymaga gotowego poprzedniego bloku kryptogramu, więc jest łańcuchem sekwencyjnym, natomiast deszyfrowanie P_i = D(C_i) ⊕ C_{i−1} korzysta tylko z bloków kryptogramu, które są znane od początku — każda porcja dostaje jako IV ostatni blok kryptogramu poprzedniej porcji i może być liczona niezależnie.

## Zadanie 3 — CTR i pomiar

Krok 1 (`dane.bin`, licznik porcji = offset/16): pula 4 vs sekwencyjnie **identyczne**, SHA-256 `49a720d2ee1b6680`, różnych bloków **65536** z 65536 (CTR nie ujawnia powtórzeń, w przeciwieństwie do ECB).

Pomiar: 8 MiB `os.urandom`, porcja **1 MiB** (1048576 B), 3 powtórzenia, mediana; CPU Intel i5-12450H — **8 rdzeni fizycznych, 12 logicznych**; Windows 11. Wszystkie wyniki równoległe bajtowo zgodne z sekwencyjnym.

| wariant | przetwarzanie (rozgrzana pula) | całość (start + rozgrzewka + przetwarzanie + zamknięcie) |
|---|---|---|
| sekwencyjnie | 3,0 ms — 2664 MiB/s | — |
| pula 1 | 25,3 ms — 316 MiB/s | 248,9 ms — 32 MiB/s |
| pula 4 | 21,4 ms — 374 MiB/s | 314,0 ms — 25 MiB/s |

**Wniosek:** równoległość opłaca się dopiero, gdy praca obliczeniowa na porcję jest znacznie większa niż koszt przekazania danych i obsługi pracowników (duże dane, wolny szyfr, długo żyjąca pula, pamięć współdzielona lub wątki bez GIL); u mnie AES z AES-NI szyfruje 8 MiB w 3 ms, więc dominowały serializacja i kopiowanie porcji między procesami (pula 1 jest ~8× wolniejsza od wersji sekwencyjnej), a przy liczeniu całości — uruchamianie procesów przez `spawn` na Windows (~250–300 ms).
