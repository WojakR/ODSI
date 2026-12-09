"""Wspólne parametry i funkcje pracowników dla laboratorium 10.

Funkcje pracowników są na poziomie modułu, żeby pula procesów (spawn na Windows)
mogła je zaimportować. Każde wywołanie tworzy własny kontekst szyfru.
"""
import hashlib
from pathlib import Path

from cryptography.hazmat.primitives.ciphers import Cipher, algorithms, modes

KLUCZ = bytes.fromhex("603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4")
IV = bytes.fromhex("000102030405060708090a0b0c0d0e0f")
NONCE = bytes.fromhex("f0f1f2f3f4f5f6f7")

PORCJA = 64 * 1024  # 65536 B = 4096 bloków AES
PRACOWNICY = 4
BLOK = 16

KATALOG = Path(__file__).resolve().parent / "pliki-dla-studentow"


def wczytaj(nazwa: str) -> bytes:
    return (KATALOG / nazwa).read_bytes()


def sha16(dane: bytes) -> str:
    return hashlib.sha256(dane).hexdigest()[:16]


def rozne_bloki(dane: bytes) -> int:
    return len({dane[i:i + BLOK] for i in range(0, len(dane), BLOK)})


def porcje(dane: bytes, rozmiar: int = PORCJA):
    """Lista (offset, bajty) kolejnych porcji."""
    return [(o, dane[o:o + rozmiar]) for o in range(0, len(dane), rozmiar)]


# ---------- ECB ----------
def ecb_szyfruj(dane: bytes) -> bytes:
    enc = Cipher(algorithms.AES(KLUCZ), modes.ECB()).encryptor()
    return enc.update(dane) + enc.finalize()


def ecb_pracownik(zadanie):
    _offset, porcja = zadanie
    return ecb_szyfruj(porcja)


# ---------- CBC ----------
def cbc_deszyfruj(iv: bytes, dane: bytes) -> bytes:
    """Deszyfrowanie CBC bez usuwania dopełnienia."""
    dec = Cipher(algorithms.AES(KLUCZ), modes.CBC(iv)).decryptor()
    return dec.update(dane) + dec.finalize()


def cbc_pracownik(zadanie):
    iv, porcja = zadanie
    return cbc_deszyfruj(iv, porcja)


def usun_pkcs7(dane: bytes) -> bytes:
    n = dane[-1]
    if not 1 <= n <= BLOK or dane[-n:] != bytes([n]) * n:
        raise ValueError("niepoprawne dopełnienie PKCS#7")
    return dane[:-n]


# ---------- CTR ----------
def licznik(numer_bloku: int) -> bytes:
    """Blok licznika: nonce (8 B) || numer bloku (8 B, big-endian)."""
    return NONCE + numer_bloku.to_bytes(8, "big")


def ctr_szyfruj(offset: int, dane: bytes) -> bytes:
    # Biblioteka zwiększa cały 128-bitowy blok licznika; numery bloków są małe,
    # więc nie ma przeniesienia do części nonce i wynik jest zgodny z treścią zadania.
    enc = Cipher(algorithms.AES(KLUCZ), modes.CTR(licznik(offset // BLOK))).encryptor()
    return enc.update(dane) + enc.finalize()


def ctr_pracownik(zadanie):
    offset, porcja = zadanie
    return ctr_szyfruj(offset, porcja)


def rozgrzewka(_):
    """Zadanie rozgrzewające: uruchamia pracownika i inicjalizuje bibliotekę."""
    return len(ctr_szyfruj(0, bytes(BLOK * 64)))
