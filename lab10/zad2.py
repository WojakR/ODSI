"""Zadanie 2 - AES-256-CBC: równoległe deszyfrowanie cbc.bin."""
from multiprocessing import Pool

from wspolne import (IV, PORCJA, PRACOWNICY, cbc_deszyfruj, cbc_pracownik,
                     sha16, usun_pkcs7, wczytaj)


def main():
    kt = wczytaj("cbc.bin")
    assert len(kt) % 16 == 0

    # porcja 0 -> IV, porcja o > 0 -> ostatni blok kryptogramu poprzedniej porcji
    zadania = [(IV if o == 0 else kt[o - 16:o], kt[o:o + PORCJA])
               for o in range(0, len(kt), PORCJA)]
    with Pool(PRACOWNICY) as pula:
        rownolegle = usun_pkcs7(b"".join(pula.map(cbc_pracownik, zadania)))

    sekwencyjnie = usun_pkcs7(cbc_deszyfruj(IV, kt))

    tekst = rownolegle.decode("utf-8")
    ostatni = tekst.rstrip("\r\n").splitlines()[-1]

    print(f"cbc.bin: {len(kt)} B, porcji: {len(zadania)}, pracowników: {PRACOWNICY}")
    print(f"identyczne z sekwencyjnym: {rownolegle == sekwencyjnie}")
    print(f"długość tekstu: {len(rownolegle)} B")
    print(f"SHA-256 tekstu: {sha16(rownolegle)}")
    print(f"ostatni wiersz: {ostatni}")


if __name__ == "__main__":
    main()
