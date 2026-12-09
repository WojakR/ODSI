# Przewodnik do laboratorium 10

## Co masz umieć po zajęciach

Wyprowadzić sposób podziału ECB/CBC/CTR z zależności między blokami i rozróżnić poprawność kryptogramu od opłacalności równoległości.

## Kontrola na początku zajęć

Uruchom własny przykład puli dla prostych liczb. Wyniki muszą wrócić w kolejności wejścia. W Pythonie funkcja pracownika musi być dostępna do importu (na poziomie modułu), a uruchomienie puli osłonięte `if __name__ == "__main__":`. Wykonuj program z pliku; notebook komplikuje pulę procesów.

## Wskazówki

- Najpierw sprawdź wersję sekwencyjną, potem dwie porcje, dopiero potem pulę. Porcja 64 KiB zawiera 4096 bloków AES. Ostatnia porcja może być krótsza, ale dla ECB/CBC musi zawierać pełne bloki.
- Każdy pracownik tworzy własny kontekst szyfru. Nie dziel jednego zmiennego kontekstu między wątki. Zakończ operację zgodnie z API biblioteki.
- CBC: dla porcji zaczynającej się od bajtu o > 0 IV to bajty kryptogramu `[o-16:o]`. Nie są to poprzednie bajty tekstu jawnego. Usuń padding dopiero po złożeniu całości.
- CTR: dla o = 65536 początkowy licznik wynosi 4096. Wszystkie porcje zaczynają się na granicy bloku. Powtórzenie licznika w każdej porcji daje błędny i niebezpieczny wynik.
- Zmienna `przepustowosc = liczba_bajtow / 1048576 / czas_s`. Porównuj całe kryptogramy, nie tylko pierwsze bajty czy sam czas.
- Obowiązkowy pomiar to 8 MiB: sekwencyjnie, pula 1 i 4, po 3 powtórzenia. 128 MiB i pula 2 są dodatkowe. Zapisz rozmiar porcji. Rozgrzej pracowników i bibliotekę; pierwszy wynik może zawierać inicjalizację.
- Czas przetwarzania obejmuje również kopiowanie i łączenie porcji. Czas całości obejmuje dodatkowo start, rozgrzewkę i zamknięcie puli. Losowanie danych i sprawdzenie wyniku są poza zegarem. Nie oczekuj konkretnego przyspieszenia.

## Punkty kontrolne

ECB, CBC i CTR: wersje równoległe są bajtowo identyczne z sekwencyjnymi. Potrafisz wyjaśnić wybór IV/licznika porcji i wskazać koszty dominujące w pomiarze. Stałe klucze i nonce służą wyłącznie temu lokalnemu eksperymentowi; nie przenoś ich do rzeczywistego szyfrowania.

## Krótki raport i dowody

Na bieżąco zapisuj: wejście, oczekiwany wynik, wynik przed, wynik po i jednozdaniowy wniosek. Na pierwszej stronie podaj dane autora, repozytorium i commit, następnie trzy zwięzłe sekcje zadań. Pełne logi, ładunki i polecenia mogą być w `dowody.md` w repozytorium. Nie kopiuj tokenów ani kluczy prywatnych. Oddajesz jeden plik raportu do końca zajęć; części dodatkowe nie wpływają na pełną punktację.

Nie czekaj do końca z diagnozą problemu. Po 5 minutach bez postępu wróć do punktu kontrolnego i pokaż prowadzącemu ostatni działający krok, wejście oraz komunikat błędu.
