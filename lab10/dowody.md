# Laboratorium 10 – dowody (pełne wyjścia)

Uruchomienie: 2026-12-09, Windows 11, Python 3.14.2, cryptography 50.0.2,
Intel Core i5-12450H (8 rdzeni fizycznych: 4P + 4E, 12 logicznych). Polecenia: `README.md`.

## Z1. ECB (`python zad1.py`)

```text
dane.bin: 1048576 B, porcji: 16, pracowników: 4
identyczne z sekwencyjnym: True
SHA-256 kryptogramu: 393bf238029cfbf8
bloków 16 B: 65536, różnych: 32768
różnych bloków w tekście jawnym: 32768
```

Dodatkowa kontrola tekstu jawnego: druga połowa `dane.bin` (od bajtu 524288) jest kopią pierwszej –
każdy blok 16 B występuje dokładnie 2 razy (blok 0 powtarza się jako blok 32768).
Kryptogram ECB ma identyczną strukturę powtórzeń.

## Z2. CBC (`python zad2.py`)

```text
cbc.bin: 1359856 B, porcji: 21, pracowników: 4
identyczne z sekwencyjnym: True
długość tekstu: 1359846 B
SHA-256 tekstu: 829b2726e1c41c53
ostatni wiersz: Wiersz 16384: koniec pliku, słowo kontrolne RUBIN-2048.
```

Dopełnienie: 1359856 − 1359846 = 10 B (`0a` × 10).

## Z3. CTR i pomiar (`python zad3.py`)

```text
== Krok 1: dane.bin, CTR, porcje 64 KiB, pula 4 ==
identyczne z sekwencyjnym: True
SHA-256 kryptogramu: 49a720d2ee1b6680
bloków 16 B: 65536, różnych: 65536

== Kroki 2-3: 8 MiB losowych danych, porcja 1024 KiB, 3 powtórzenia, mediana ==
rdzenie logiczne (os.cpu_count): 12
Python 3.14.2, Windows 11, pula: multiprocessing.Pool (procesy)
SHA-256 kryptogramu sekwencyjnego: 05c17278d23b63d0

| wariant | przetwarzanie [ms] | MiB/s | całość [ms] | MiB/s | zgodne |
|---|---|---|---|---|---|
| sekwencyjnie | 3.0 | 2664 | — | — | True |
| pula 1 | 25.3 | 316 | 248.9 | 32 | True |
| pula 4 | 21.4 | 374 | 314.0 | 25 | True |

Pojedyncze pomiary [ms]:
  sekwencyjnie: 3.1, 3.0, 2.9
  pula 1: przetwarzanie 25.9, 24.7, 25.3; całość 245.9, 248.9, 252.8
  pula 4: przetwarzanie 18.9, 22.4, 21.4; całość 390.8, 306.6, 314.0
```

SHA-256 z kroku 2 zmienia się przy każdym uruchomieniu (nowe losowe dane); wcześniejszy przebieg dał
bardzo podobne czasy (sekwencyjnie 3,0 ms; pula 1: 28,0 / 271,0 ms; pula 4: 21,4 / 300,5 ms).

Metoda pomiaru (`time.perf_counter`):
- **sekwencyjnie** – jedno wywołanie `encryptor.update + finalize` na 8 MiB, po rozgrzaniu biblioteki;
- **przetwarzanie** – w gotowej puli, po odebraniu wyników `4·n` zadań rozgrzewających: podział na porcje 1 MiB,
  `pool.map` (pickle i przesłanie danych do procesów, AES, odesłanie wyników) i `b"".join`;
- **całość** – `Pool(n)` + rozgrzewka + przetwarzanie + `close()`/`join()`;
- losowanie danych, SHA-256 i porównanie z wynikiem sekwencyjnym poza zegarem.
