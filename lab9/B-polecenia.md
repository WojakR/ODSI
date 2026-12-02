# Laboratorium 9 - CA, TLS i mTLS

**3 zadania po 1 pkt. 90 minut (2 × 45).** Plan: 10 minut wprowadzenia, 25 + 20 + 20 minut na zadania, 15 minut na raport i oddanie. Na początku zajęć uruchom przygotowane stanowisko według `START.md`. Piszesz polecenia OpenSSL i konfigurację Apache. Kontener zawiera Apache 2.4 z mod_ssl, OpenSSL 3 i curl.

Pracujesz na lokalnym serwerze z pakietu.

## Uruchomienie i sprawdzanie

Wszystkie polecenia wykonuj w katalogu `pliki-dla-studentow`. Uruchom `docker compose up -d web`. Klucze, żądania i certyfikaty twórz w katalogu `pki/` poleceniem `docker compose run --rm narzedzia ARGUMENTY_OPENSSL`, np. `docker compose run --rm narzedzia version`. Katalog roboczy narzędzia to `/pki`, więc nazwy plików podajesz bez ścieżki. Pliki rozszerzeń `*.ext` twórz edytorem w `pki/`.

Konfigurację TLS wpisuj do `konfiguracja/tls.conf`. W kontenerze serwera katalog `pki/` jest widoczny jako `/pki`, tylko do odczytu. Po zmianie wykonaj `docker compose exec web httpd -t`, a po wyniku `Syntax OK`: `docker compose restart web`. Testy HTTPS wykonuj w kontenerze: `docker compose exec web curl ...`. Logi: `docker compose logs --tail 30 web`. Hasło do klucza CA jest ćwiczeniowe; nie wpisuj go do raportu.

## Pomoc i zapis wyników

Pomoc podczas zajęć: `pliki-dla-studentow/PRZEWODNIK.md`. Raport ma jedną stronę: zwięzłe wyniki i wnioski. Długie polecenia, ładunki i logi możesz zapisać w `dowody.md` w repozytorium, wskazując sekcje w raporcie. Skracaj tokeny; nie zapisuj haseł ani kluczy prywatnych. Część dodatkowa nie jest wymagana na pełne 3 pkt.

Błąd TLS występuje przed odpowiedzią HTTP: `000` wypisywane przez curl nie jest kodem HTTP. Kod procesu odczytaj natychmiast (`$LASTEXITCODE` w PowerShell, `echo $?` w sh). Dla odrzuconego mTLS kod curl zależy od wersji TLS i biblioteki; liczy się przyczyna odmowy, nie dokładna liczba 35 lub 56. Nie używaj `-k`.

## Zadanie 1 - Lokalny urząd certyfikacji (25 min, 1 pkt)

1. Utwórz klucz prywatny CA `ca.key` (EC P-256 albo RSA 3072) zaszyfrowany hasłem. Utwórz samopodpisany certyfikat `ca.crt` ważny 30 dni, z `basicConstraints = critical, CA:TRUE` i `keyUsage = critical, keyCertSign, cRLSign`. W polu CN umieść `Lab9 CA` i swój login GitHub.
2. Utwórz klucz serwera `serwer.key` bez hasła i żądanie `serwer.csr` z CN `localhost`.
3. Podpisz żądanie kluczem CA, tworząc `serwer.crt` ważny 30 dni, z SHA-256. Rozszerzenia zapisz w `serwer.ext` i przekaż opcją `-extfile`: `subjectAltName = DNS:localhost`, `extendedKeyUsage = serverAuth`, `keyUsage = critical, digitalSignature`, `basicConstraints = critical, CA:FALSE`.
4. Sprawdź łańcuch i przeznaczenie: `verify -CAfile ca.crt -purpose sslserver serwer.crt`. Wyświetl certyfikat poleceniem `x509 -in serwer.crt -noout -text` i odszukaj issuer, subject, SAN oraz EKU.

**W raporcie:** odnośnik do poleceń OpenSSL w README lub `dowody.md` (bez haseł), wynik weryfikacji, issuer i subject certyfikatu serwera, SAN i EKU oraz jedno zdanie: dlaczego certyfikat serwera ma mieć `CA:FALSE`.

## Zadanie 2 - HTTPS w Apache (20 min, 1 pkt)

1. W `tls.conf` dodaj nasłuch na porcie 8443 i blok `VirtualHost` z `SSLEngine on`, certyfikatem i kluczem serwera z `/pki`. Dopuść tylko TLS 1.2 i TLS 1.3. W bloku dodaj `CustomLog /proc/self/fd/1 tls`.
2. Sprawdź składnię, zrestartuj serwer i wykonaj w kontenerze trzy próby `curl -sS -o /dev/null -w "%{http_code}\n"`:
   - z zaufanym CA: `--cacert /pki/ca.crt https://localhost:8443/`;
   - bez wskazania CA: `https://localhost:8443/`;
   - z zaufanym CA i inną nazwą: `--cacert /pki/ca.crt https://127.0.0.1:8443/`.
3. Odczytaj wersję TLS i wynik weryfikacji: `docker compose exec web sh -c "openssl s_client -connect localhost:8443 -CAfile /pki/ca.crt -verify_hostname localhost -verify_return_error -brief </dev/null"`.

**W raporcie:** tabela trzech prób z kodem HTTP albo komunikatem i kodem błędu curl, wersja TLS, jeden wpis logu oraz jedno zdanie: co sprawdza klient poza poprawnym podpisem certyfikatu.

## Zadanie 3 - Wzajemne uwierzytelnienie mTLS (20 min, 1 pkt)

1. Wystaw kluczem CA certyfikat klienta `klient.crt` z kluczem `klient.key`: CN `student-` i Twój login GitHub, `extendedKeyUsage = clientAuth`, `keyUsage = critical, digitalSignature`, `basicConstraints = critical, CA:FALSE`. Sprawdź go: `verify -CAfile ca.crt -purpose sslclient klient.crt`.
2. Dodaj `Listen 9443` i drugi `VirtualHost` na porcie 9443. Powtórz w nim `SSLEngine`, certyfikat i klucz serwera, ograniczenie wersji TLS oraz `CustomLog /proc/self/fd/1 tls` z zadania 2; ustaw `DocumentRoot` na `/usr/local/apache2/htdocs-mtls`. Wymagaj certyfikatu klienta wystawionego przez Twoje CA: `SSLVerifyClient require`, `SSLVerifyDepth 1`, `SSLCACertificateFile /pki/ca.crt`. Port 8443 ma działać bez zmian.
3. Wykonaj trzy próby do `https://localhost:9443/`, zawsze z `--cacert /pki/ca.crt`: bez certyfikatu klienta, z `--cert /pki/klient.crt --key /pki/klient.key` oraz z certyfikatem z obcego CA: `--cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key`.
4. W logu znajdź wpis z CN klienta i wynikiem weryfikacji oraz komunikaty o odrzuconych połączeniach.

**W raporcie:** tabela trzech prób z wynikiem, wpisy z logu oraz jedno zdanie: dlaczego poprawny certyfikat klienta potwierdza tożsamość, ale nie musi dawać prawa dostępu do zasobu.

## Dodatkowo - dla chętnych, poza zakresem 90 minut

Te ćwiczenia nie są wymagane do uzyskania pełnych 3 pkt ani do raportu.

- Wystaw certyfikat serwera z SAN `DNS:localhost, IP:127.0.0.1` i powtórz trzecią próbę z zadania 2.
- Na porcie 9443 dopuść tylko swój certyfikat klienta, np. `Require expr "%{SSL_CLIENT_S_DN_CN} == 'student-login'"`. Sprawdź odmowę dla innego certyfikatu z Twojego CA.

## Oddanie - jeden plik raportu do końca zajęć

Oddaj **jeden plik w formacie tekstowym**, np. **TXT, MD lub PDF z tekstem**. **Nazwa pliku jest dowolna.**. Raport do jednej strony link do repozytorium GitHub, identyfikator commitu oraz wyniki i krótkie odpowiedzi z trzech zadań. Uzupełniaj go podczas pracy; oddaj również ukończone części.

W repozytorium umieść własny `tls.conf`, pliki `*.ext`, certyfikaty `ca.crt`, `serwer.crt`, `klient.crt` i README z poleceniami. **Nie umieszczaj żadnych kluczy prywatnych (`*.key`).** Pakiet zawiera odpowiedni `.gitignore`. Repozytorium musi być dostępne dla prowadzącego. Nie oddawaj ZIP-a, osobnych załączników ani samych zrzutów ekranu.

## Punktacja

Za każde zadanie: **0,50 pkt** za działające własne polecenia i konfigurację w repozytorium, **0,25 pkt** za wymagane wyniki w raporcie i **0,25 pkt** za poprawne wyjaśnienie. Łącznie **3 pkt**. Instalacja środowiska nie jest osobnym zadaniem punktowanym.
