# Laboratorium 9 – CA, TLS i mTLS

Środowisko: Docker Desktop, obraz `httpd:2.4-alpine` (Apache 2.4.69, OpenSSL 3.5.10, curl).
Wszystkie polecenia wykonywane w PowerShell w katalogu `pliki-dla-studentow`.

## Zawartość
- `pliki-dla-studentow/konfiguracja/tls.conf` – vhost 8443 (TLS) i 9443 (mTLS)
- `pliki-dla-studentow/pki/serwer.ext`, `klient.ext` – rozszerzenia certyfikatów
- `pliki-dla-studentow/pki/ca.crt`, `serwer.crt`, `klient.crt` – certyfikaty (klucze `*.key` są w `.gitignore`)
- `raport.md` – raport, `dowody.md` – pełne wyjścia poleceń

## Polecenia OpenSSL

Hasło CA nie jest wpisywane w poleceniu: jest w lokalnej zmiennej środowiskowej `CA_PASS`
(plik `.env`, w `.gitignore`), przekazywanej do kontenera przez `-e CA_PASS` i czytanej przez `env:CA_PASS`.
Zamiast tego można pominąć `-pass`/`-passin` – wtedy openssl zapyta o hasło interaktywnie.

```powershell
docker compose up -d web
```

### Zadanie 1 – CA i certyfikat serwera

```powershell
# klucz CA (EC P-256, zaszyfrowany AES-256) i samopodpisany certyfikat CA na 30 dni
docker compose run --rm -e CA_PASS narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -aes256 -pass env:CA_PASS -out ca.key
docker compose run --rm -e CA_PASS narzedzia req -new -x509 -key ca.key -passin env:CA_PASS -days 30 -sha256 -subj "/CN=Lab9 CA WojakR" -addext "basicConstraints=critical,CA:TRUE" -addext "keyUsage=critical,keyCertSign,cRLSign" -out ca.crt

# klucz serwera bez hasła i CSR
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out serwer.key
docker compose run --rm narzedzia req -new -key serwer.key -subj "/CN=localhost" -out serwer.csr

# podpisanie CSR kluczem CA z rozszerzeniami z serwer.ext
docker compose run --rm -e CA_PASS narzedzia x509 -req -in serwer.csr -CA ca.crt -CAkey ca.key -passin env:CA_PASS -CAcreateserial -days 30 -sha256 -extfile serwer.ext -out serwer.crt

# weryfikacja
docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslserver serwer.crt
docker compose run --rm narzedzia x509 -in serwer.crt -noout -text
```

### Zadanie 2 – HTTPS na 8443

```powershell
docker compose exec web httpd -t
docker compose restart web
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:8443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" https://localhost:8443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://127.0.0.1:8443/
docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"
```

### Zadanie 3 – certyfikat klienta i mTLS na 9443

```powershell
docker compose run --rm narzedzia genpkey -algorithm EC -pkeyopt ec_paramgen_curve:P-256 -out klient.key
docker compose run --rm narzedzia req -new -key klient.key -subj "/CN=student-WojakR" -out klient.csr
docker compose run --rm -e CA_PASS narzedzia x509 -req -in klient.csr -CA ca.crt -CAkey ca.key -passin env:CA_PASS -CAserial ca.srl -days 30 -sha256 -extfile klient.ext -out klient.crt
docker compose run --rm narzedzia verify -CAfile ca.crt -purpose sslclient klient.crt

docker compose exec web httpd -t
docker compose restart web
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:9443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/klient.crt --key /pki/klient.key https://localhost:9443/
docker compose exec web curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt --cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key https://localhost:9443/
docker compose logs --tail 30 web
```

Kod procesu curl odczytywany od razu po każdej próbie: `$LASTEXITCODE`.
