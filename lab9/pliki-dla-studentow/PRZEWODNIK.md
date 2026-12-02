# Przewodnik do laboratorium 9

## Co masz umieć po zajęciach

Wystawić certyfikat o konkretnym przeznaczeniu, rozróżnić zaufanie do CA od zgodności nazwy i sprawdzić uwierzytelnienie klienta osobno od uprawnień do zasobu.

## Kontrola na początku zajęć

Wykonaj START.md. Sprawdź `docker compose run --rm narzedzia version`. Wypisz kolejność: klucz CA, certyfikat CA, klucz serwera, CSR, podpisany certyfikat. Zapisz obok każdego pliku, czy zawiera klucz prywatny.

## Mapa poleceń (argumenty dobierasz według B)

- `genpkey`: generowanie klucza; `-algorithm`, `-pkeyopt`, `-out`. Dla EC wybierz krzywą P-256. Hasła nie zapisuj w poleceniu.
- `req -new -x509`: certyfikat samopodpisany; `-key`, `-days`, `-subj`, powtarzane `-addext`. `req -new` bez `-x509` tworzy CSR.
- `x509 -req`: podpisanie CSR; `-in`, `-CA`, `-CAkey`, `-CAcreateserial`, `-days`, `-sha256`, `-extfile`, `-out`.
- `verify -purpose sslserver` lub `sslclient`: weryfikacja łańcucha i przeznaczenia. Nazwę serwera sprawdź dodatkowo curl lub `s_client -verify_hostname`.
- Narzędzie pracuje w `/pki`; zapis `serwer.key` trafia do lokalnego `pki/serwer.key`. Apache wymaga bezwzględnej ścieżki `/pki/serwer.key`.

## Wskazówki i punkty kontrolne

- Rozszerzenia certyfikatu wydanego przez CA muszą znaleźć się w poleceniu podpisującym, nie tylko w CSR. Sprawdź gotowy certyfikat przez `x509 -text`.
- Najpierw uruchom TLS 8443 i sprawdź trzy przypadki. Potem dodaj mTLS 9443; obie konfiguracje potrzebują certyfikatu serwera i włączonego TLS.
- SAN `DNS:localhost` nie potwierdza adresu IP 127.0.0.1. Sam CN nie zastępuje SAN w tym ćwiczeniu.
- Jeśli `httpd -t` wykrywa błąd, popraw plik przed restartem. Po nieudanym restarcie użyj `docker compose logs web`, przywróć poprawną konfigurację i `docker compose up -d web`.
- Błąd uścisku dłoni nie daje HTTP 403; curl może pokazać `000`. Zapisz komunikat i kod procesu. Brak certyfikatu klienta może dawać różne kody curl w różnych wersjach.
- `s_client` domyślnie może kontynuować mimo błędu weryfikacji; dlatego w B używamy `-verify_return_error`.

Na końcu port 8443 działa bez certyfikatu klienta, 9443 wymaga właściwego certyfikatu, a próby z obcym CA są odrzucone. Nie zastępuj weryfikacji opcją `-k`.

## Krótki raport i dowody

Na bieżąco zapisuj: wejście, oczekiwany wynik, wynik przed, wynik po i jednozdaniowy wniosek. Na pierwszej stronie podaj dane autora, repozytorium i commit, następnie trzy zwięzłe sekcje zadań. Pełne logi, ładunki i polecenia mogą być w `dowody.md` w repozytorium. Nie kopiuj tokenów ani kluczy prywatnych. Oddajesz jeden plik raportu do końca zajęć; części dodatkowe nie wpływają na pełną punktację.

Nie czekaj do końca z diagnozą problemu. Po 5 minutach bez postępu wróć do punktu kontrolnego i pokaż prowadzącemu ostatni działający krok, wejście oraz komunikat błędu.
