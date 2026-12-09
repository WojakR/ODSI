# Laboratorium 10 – Szyfrowanie równoległe

Język: **Python 3.14**, pula procesów `multiprocessing.Pool` (4 pracowników), AES z biblioteki
[`cryptography`](https://pypi.org/project/cryptography/) (testowane na 50.0.2).

## Wymagania

```powershell
pip install cryptography
```

## Uruchomienie (w katalogu `lab10`)

```powershell
python zad1.py
python zad2.py
python zad3.py
```

## Zawartość

- `wspolne.py` – klucz, IV, nonce, rozmiar porcji, funkcje pracowników (ECB, CBC, CTR) i pomocnicze (SHA-256, liczba różnych bloków, PKCS#7)
- `zad1.py` – ECB: szyfrowanie porcji 64 KiB w puli, porównanie z jednym wywołaniem sekwencyjnym, SHA-256, liczba różnych bloków
- `zad2.py` – CBC: równoległe deszyfrowanie `cbc.bin` (IV porcji = ostatni blok kryptogramu poprzedniej porcji), PKCS#7 usuwane raz na końcu
- `zad3.py` – CTR: krok 1 na `dane.bin` (licznik porcji = offset / 16) oraz pomiar 8 MiB losowych danych (sekwencyjnie, pula 1 i 4; 3 powtórzenia, mediana; osobno czas przetwarzania w rozgrzanej puli i czas całości)
- `raport.md` – raport, `dowody.md` – pełne wyjścia programów

Dane do pomiaru (8 MiB z `os.urandom`) są generowane w pamięci i nie są zapisywane na dysk.
Pliki wejściowe `dane.bin` i `cbc.bin` są w `pliki-dla-studentow/` (czytane binarnie).
