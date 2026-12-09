# Laboratorium 10 - Szyfrowanie równoległe

**3 zadania po 1 pkt. 90 minut (2 × 45).** Plan: 10 minut wprowadzenia, 20 + 20 + 25 minut na zadania, 15 minut na raport i oddanie. Napisz cały kod w **dowolnym języku** z pulą procesów lub wątków. Użyj biblioteki AES; nie implementuj AES od podstaw. Wystarczy prosty program bez menu.

## Wspólne parametry

- Klucz AES-256 (hex): `603deb1015ca71be2b73aef0857d77811f352c073b6108d72d9810a30914dff4`.
- IV dla CBC (hex): `000102030405060708090a0b0c0d0e0f`.
- Nonce dla CTR (hex): `f0f1f2f3f4f5f6f7`. Blok licznika to nonce (8 B) i numer bloku (8 B, big-endian), numeracja od 0.
- Porcja w zadaniach 1-3: **64 KiB** (65536 B). Pula: **4 pracowników**. Wyniki porcji łącz w kolejności porcji.

Stały klucz, IV i nonce służą wyłącznie odtwarzalności tego ćwiczenia. Przy rzeczywistym szyfrowaniu nie wolno powtarzać pary (klucz, nonce/licznik) CTR; CBC wymaga nieprzewidywalnego IV. ECB, CBC i CTR same nie zapewniają integralności.

Pliki `dane.bin` (1 MiB) i `cbc.bin` czytaj **binarnie**. Każdą wersję równoległą porównaj bajt po bajcie z wersją sekwencyjną. SHA-256 policz biblioteką; w raporcie wystarczy pierwszych 16 znaków hex.

## Pomoc i zapis wyników

Pomoc podczas zajęć: `pliki-dla-studentow/PRZEWODNIK.md`. Raport ma jedną stronę: zwięzłe wyniki i wnioski. Długie polecenia, ładunki i logi możesz zapisać w `dowody.md` w repozytorium, wskazując sekcje w raporcie. Skracaj tokeny; nie zapisuj haseł ani kluczy prywatnych. Część dodatkowa nie jest wymagana na pełne 3 pkt.

## Zadanie 1 - ECB równolegle (20 min, 1 pkt)

1. Podziel `dane.bin` na porcje 64 KiB. Zaszyfruj każdą porcję AES-256-ECB bez dopełnienia w puli 4 pracowników i złącz wyniki.
2. Zaszyfruj cały plik sekwencyjnie, jednym wywołaniem biblioteki. Porównaj oba kryptogramy.
3. Policz SHA-256 kryptogramu oraz liczbę różnych bloków 16 B w kryptogramie (wszystkich bloków jest 65536).

**W raporcie:** wynik porównania, SHA-256 kryptogramu, liczba różnych bloków oraz jedno zdanie: dlaczego ECB można zrównoleglić i co ujawnia liczba różnych bloków.

## Zadanie 2 - CBC: równoległe deszyfrowanie (20 min, 1 pkt)

Plik `cbc.bin` to tekst UTF-8 zaszyfrowany AES-256-CBC z dopełnieniem PKCS#7, kluczem i IV z części wspólnej.

1. Podziel kryptogram na porcje 64 KiB. Odszyfruj porcje w puli CBC bez usuwania dopełnienia. Porcja 0 dostaje IV z B, a porcja i > 0 dostaje jako IV ostatni blok 16 B porcji i − 1 **kryptogramu**.
2. Złącz wyniki i usuń dopełnienie PKCS#7 jeden raz, na końcu. Porównaj z odszyfrowaniem sekwencyjnym.
3. Wypisz długość tekstu w bajtach, SHA-256 tekstu i ostatni wiersz tekstu.

**W raporcie:** wynik porównania, długość, SHA-256, ostatni wiersz oraz jedno zdanie: dlaczego szyfrowania CBC nie da się zrównoleglić, a deszyfrowanie tak.

## Zadanie 3 - CTR i uczciwy pomiar (25 min, 1 pkt)

1. Zaszyfruj `dane.bin` AES-256-CTR w puli 4 pracowników. Porcja zaczynająca się od bajtu o zaczyna od numeru bloku o / 16. Porównaj z wersją sekwencyjną. Policz SHA-256 i liczbę różnych bloków 16 B kryptogramu.
2. Wygeneruj jeden bufor losowych danych 8 MiB (nie zapisuj go w repozytorium). Dla tych samych danych zmierz czas szyfrowania CTR: sekwencyjnie oraz w puli 1 i 4 pracowników. Rozmiar porcji dobierz sam (wielokrotność 16 B) i podaj go w raporcie.
3. Każdy wariant wykonaj 3 razy i podaj medianę. Dla puli zmierz osobno czas przetwarzania danych w gotowej, rozgrzanej puli oraz czas całości: start, rozgrzanie, przetwarzanie i zamknięcie puli. Utworzenie obiektu puli nie zawsze uruchamia pracowników; przed pomiarem przetwarzania wykonaj i odbierz zadania rozgrzewające. Czas przetwarzania obejmuje podział, przesłanie danych i połączenie wyników; nie nazywaj go czasem samego AES. Losowanie danych, SHA-256 i porównanie wyników wykonuj poza pomiarem. Policz przepustowość w MiB/s. Każdy wynik równoległy porównaj z sekwencyjnym.

**W raporcie:** wynik porównania i SHA-256 z kroku 1, tabela czasów dla 8 MiB (sekwencyjnie, pula 1 i 4), liczba rdzeni procesora, język i rodzaj puli oraz jedno zdanie: kiedy równoległość się opłaca i co ją ograniczyło w Twoim pomiarze.

## Dodatkowo - dla chętnych, poza zakresem 90 minut

Te ćwiczenia nie są wymagane do uzyskania pełnych 3 pkt ani do raportu.

- Rozszerz pomiar o pulę 2 pracowników i dane 128 MiB. Porównaj procesy i wątki; brak przyspieszenia jest poprawnym wynikiem.
- Usuń kopiowanie danych do pracowników: pamięć współdzielona (np. `multiprocessing.shared_memory` lub `RawArray` z przykładu ISOD) albo wątki w języku bez globalnej blokady interpretera. Powtórz pomiar dla 128 MiB.
- Zaszyfruj `dane.bin` AES-256-GCM, zmień jeden bajt kryptogramu i sprawdź odrzucenie. Wyjaśnij, dlaczego nie można po prostu połączyć tagów policzonych osobno dla porcji.

## Oddanie - jeden plik raportu do końca zajęć

Oddaj **jeden plik w formacie tekstowym**, np. **TXT, MD lub PDF z tekstem**. **Nazwa pliku jest dowolna. Raport należy oddać do końca zajęć** w miejscu wskazanym przez prowadzącego. Raport do jednej strony zawiera imię i nazwisko, numer indeksu, wybrany język, link do repozytorium GitHub, identyfikator commitu oraz wyniki i krótkie odpowiedzi z trzech zadań. Uzupełniaj go podczas pracy; oddaj również ukończone części.

W repozytorium umieść cały napisany kod i README z wymaganymi bibliotekami i komendą uruchomienia. Nie dodawaj wygenerowanych danych do pomiarów. Repozytorium musi być dostępne dla prowadzącego. Nie oddawaj ZIP-a, osobnych załączników z kodem ani samych zrzutów ekranu.

## Punktacja

Za każde zadanie: **0,50 pkt** za działający, napisany kod w repozytorium, **0,25 pkt** za wymagane wyniki w raporcie i **0,25 pkt** za poprawne wyjaśnienie. Łącznie **3 pkt**. Wybór języka i uzyskane czasy nie wpływają na ocenę; liczy się poprawność pomiaru.
