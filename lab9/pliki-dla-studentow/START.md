# Środowisko laboratorium 9

Instrukcja na początek zajęć. Prowadzący wcześniej przygotowuje obrazy i narzędzia na stanowiskach; poniższe kroki budowania i pobierania służą także temu przygotowaniu. Wymagane: Docker z kontenerami Linux i Docker Compose. W Windows używaj Docker Desktop z WSL 2 i PowerShell albo terminala WSL. Na Linuksie wystarczy Docker Engine z Compose. Wszystkie komendy wykonuj w katalogu zawierającym `compose.yaml`.

```text
docker version
docker compose version
docker compose build web
docker compose up -d web
docker compose exec web httpd -t
docker compose exec web curl -sS http://localhost:8080/
docker compose run --rm narzedzia version
docker compose logs --tail 30 web
docker compose down
```

Oczekiwane: `Syntax OK`, strona „Laboratorium 9: serwer działa” i wersja OpenSSL 3. Przy pierwszej budowie potrzebny jest internet. Pakiet korzysta z obrazu `httpd:2.4-alpine` i instaluje `openssl` oraz `curl`. Zapis wersji: `docker compose exec web httpd -v`.

## Co zmieniasz na zajęciach

- `pki/`: klucze, żądania, certyfikaty i pliki rozszerzeń `*.ext`. Tworzysz je narzędziem `narzedzia`.
- `konfiguracja/tls.conf`: samodzielnie napisana konfiguracja TLS i mTLS.

Narzędzie `docker compose run --rm narzedzia ...` uruchamia `openssl` w katalogu `/pki`, który odpowiada `pki/` na Twoim komputerze. Hasło do klucza CA program pyta interaktywnie. Konfiguracja i `pki/` są montowane do serwera. Po zmianie sprawdź `httpd -t` i wykonaj `docker compose restart web`.

## Ścieżki i porty

| Na komputerze | W kontenerze | Uwagi |
|---|---|---|
| `pki/` | `/pki` | serwer tylko do odczytu, narzędzie do zapisu |
| `pki/obce/` | `/pki/obce` | gotowy certyfikat klienta z obcego CA |
| `konfiguracja/tls.conf` | `/usr/local/apache2/conf/tls.conf` | |
| `www/` | `/usr/local/apache2/htdocs` | strona dla portów 8080 i 8443 |
| `www-mtls/` | `/usr/local/apache2/htdocs-mtls` | strona dla portu 9443 |

Porty na `127.0.0.1`: 8080 (HTTP), 8443 (TLS, zadanie 2), 9443 (mTLS, zadanie 3). Testy wykonuj curl w kontenerze `web`, pod nazwą `localhost`. Przeglądarka na komputerze pokaże ostrzeżenie, bo nie ufa Twojemu CA; tak ma być.

## Rozwiązywanie problemów

- Serwer nie startuje po zmianie `tls.conf`: `docker compose run --rm --no-deps web httpd -t` pokaże błąd także przy zatrzymanym serwerze. Częsta przyczyna: brak pliku w `/pki`.
- Git Bash w Windows zamienia argumenty zaczynające się od `/`, np. `-subj "/CN=..."` lub `/pki/ca.crt`. Używaj PowerShell albo WSL, ewentualnie ustaw `MSYS_NO_PATHCONV=1`.
- `unable to load CA private key`: błędne hasło do `ca.key`.
- Zajęty port: w lokalnym pliku `.env` zapisz np. `LAB09_TLS_PORT=18443`. Dotyczy tylko dostępu z komputera; testy w kontenerze używają portów 8443 i 9443.
- Plik `.ext` z Windows: zapisz go z końcami wierszy LF i kodowaniem UTF-8 bez BOM.

Klucze w `pki/` są ćwiczeniowe. Nie dodawaj ich do GitHuba; `.gitignore` pomija `pki/*.key`. Polecenie `docker compose down` zatrzymuje środowisko i zachowuje pliki w `pki/` oraz konfigurację.
