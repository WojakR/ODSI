"""Zadanie 3 - AES-256-CTR równolegle i pomiar czasu (8 MiB, sekwencyjnie / pula 1 / pula 4)."""
import os
import platform
import statistics
import time
from multiprocessing import Pool

from wspolne import (PRACOWNICY, ctr_pracownik, ctr_szyfruj, porcje,
                     rozgrzewka, rozne_bloki, sha16, wczytaj)

ROZMIAR_POMIARU = 8 * 1024 * 1024
PORCJA_POMIARU = 1024 * 1024  # 1 MiB = 65536 bloków; 8 porcji na 8 MiB
POWTORZENIA = 3
MIB = 1024 * 1024


def krok1():
    dane = wczytaj("dane.bin")
    with Pool(PRACOWNICY) as pula:
        rownolegle = b"".join(pula.map(ctr_pracownik, porcje(dane)))
    sekwencyjnie = ctr_szyfruj(0, dane)
    print("== Krok 1: dane.bin, CTR, porcje 64 KiB, pula 4 ==")
    print(f"identyczne z sekwencyjnym: {rownolegle == sekwencyjnie}")
    print(f"SHA-256 kryptogramu: {sha16(rownolegle)}")
    print(f"bloków 16 B: {len(rownolegle) // 16}, różnych: {rozne_bloki(rownolegle)}")


def przetworz(pula, dane):
    """Czas przetwarzania obejmuje podział, przesłanie danych i złączenie wyników."""
    return b"".join(pula.map(ctr_pracownik, porcje(dane, PORCJA_POMIARU), chunksize=1))


def pomiar_puli(n, dane):
    t0 = time.perf_counter()
    pula = Pool(n)
    # rozgrzewka: po kilka zadań na pracownika, wyniki odebrane przed pomiarem
    pula.map(rozgrzewka, range(4 * n), chunksize=1)
    t1 = time.perf_counter()
    wynik = przetworz(pula, dane)
    t2 = time.perf_counter()
    pula.close()
    pula.join()
    t3 = time.perf_counter()
    return t2 - t1, t3 - t0, wynik


def krok2_3():
    dane = os.urandom(ROZMIAR_POMIARU)  # poza pomiarem, nie zapisywane na dysk
    ctr_szyfruj(0, dane[:PORCJA_POMIARU])  # rozgrzanie biblioteki w procesie głównym

    czasy_seq = []
    wzorzec = None
    for _ in range(POWTORZENIA):
        t0 = time.perf_counter()
        wynik = ctr_szyfruj(0, dane)
        czasy_seq.append(time.perf_counter() - t0)
        wzorzec = wynik
    sha_wzorca = sha16(wzorzec)

    wiersze = [("sekwencyjnie", statistics.median(czasy_seq), None, czasy_seq, None, True)]
    for n in (1, PRACOWNICY):
        przetw, calosc, zgodne = [], [], True
        for _ in range(POWTORZENIA):
            tp, tc, wynik = pomiar_puli(n, dane)
            przetw.append(tp)
            calosc.append(tc)
            zgodne &= wynik == wzorzec  # porównanie poza pomiarem
        wiersze.append((f"pula {n}", statistics.median(przetw), statistics.median(calosc),
                        przetw, calosc, zgodne))

    print()
    print(f"== Kroki 2-3: {ROZMIAR_POMIARU // MIB} MiB losowych danych, porcja "
          f"{PORCJA_POMIARU // 1024} KiB, {POWTORZENIA} powtórzenia, mediana ==")
    print(f"rdzenie logiczne (os.cpu_count): {os.cpu_count()}")
    print(f"Python {platform.python_version()}, {platform.system()} {platform.release()}, "
          f"pula: multiprocessing.Pool (procesy)")
    print(f"SHA-256 kryptogramu sekwencyjnego: {sha_wzorca}")
    print()
    print("| wariant | przetwarzanie [ms] | MiB/s | całość [ms] | MiB/s | zgodne |")
    print("|---|---|---|---|---|---|")
    mib = ROZMIAR_POMIARU / MIB
    for nazwa, tp, tc, _, _, zgodne in wiersze:
        c = f"{tc * 1000:.1f} | {mib / tc:.0f}" if tc is not None else "— | —"
        print(f"| {nazwa} | {tp * 1000:.1f} | {mib / tp:.0f} | {c} | {zgodne} |")
    print()
    print("Pojedyncze pomiary [ms]:")
    for nazwa, _, _, lp, lc, _ in wiersze:
        s = ", ".join(f"{x * 1000:.1f}" for x in lp)
        if lc is None:
            print(f"  {nazwa}: {s}")
        else:
            print(f"  {nazwa}: przetwarzanie {s}; całość " + ", ".join(f"{x * 1000:.1f}" for x in lc))


if __name__ == "__main__":
    krok1()
    krok2_3()
