"""Zadanie 1 - AES-256-ECB równolegle (porcje 64 KiB, pula 4 procesów)."""
from multiprocessing import Pool

from wspolne import (PRACOWNICY, ecb_pracownik, ecb_szyfruj, porcje,
                     rozne_bloki, sha16, wczytaj)


def main():
    dane = wczytaj("dane.bin")
    assert len(dane) % 16 == 0

    zadania = porcje(dane)
    with Pool(PRACOWNICY) as pula:
        rownolegle = b"".join(pula.map(ecb_pracownik, zadania))

    sekwencyjnie = ecb_szyfruj(dane)  # jedno wywołanie biblioteki dla całego pliku

    print(f"dane.bin: {len(dane)} B, porcji: {len(zadania)}, pracowników: {PRACOWNICY}")
    print(f"identyczne z sekwencyjnym: {rownolegle == sekwencyjnie}")
    print(f"SHA-256 kryptogramu: {sha16(rownolegle)}")
    print(f"bloków 16 B: {len(rownolegle) // 16}, różnych: {rozne_bloki(rownolegle)}")
    print(f"różnych bloków w tekście jawnym: {rozne_bloki(dane)}")


if __name__ == "__main__":
    main()
