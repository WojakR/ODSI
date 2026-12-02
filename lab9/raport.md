# ODSI — Laboratorium 9 (CA, TLS i mTLS)

**Imię i nazwisko:** Wojciech Regulski
**Nr indeksu:** 337612
**Środowisko:** Docker, Apache 2.4.69 + mod_ssl, OpenSSL 3.5.10, curl
**GitHub:** https://github.com/WojakR/ODSI (katalog `lab9`)  **commit:** 6b7264c

Polecenia: `README.md`. Pełne wyjścia i logi: `dowody.md`. Konfiguracja: `pliki-dla-studentow/konfiguracja/tls.conf`.

## Zadanie 1 — Lokalny CA

CA: klucz EC P-256 zaszyfrowany AES-256, `ca.crt` „CN=Lab9 CA WojakR”, 30 dni, `CA:TRUE` (critical), `keyCertSign, cRLSign` (critical). Serwer: klucz EC P-256 bez hasła, CSR z CN `localhost`, podpis ECDSA-SHA256, rozszerzenia z `serwer.ext` (dowody: „Z1”).

| | wartość |
|---|---|
| `verify -CAfile ca.crt -purpose sslserver serwer.crt` | **serwer.crt: OK** |
| Issuer | CN=Lab9 CA WojakR |
| Subject | CN=localhost |
| SAN | DNS:localhost |
| EKU | TLS Web Server Authentication (serverAuth) |

**Dlaczego `CA:FALSE`:** gdyby certyfikat serwera miał `CA:TRUE`, każdy, kto zdobędzie klucz serwera, mógłby wystawiać nim certyfikaty dla dowolnych nazw, którym klienci ufający naszemu CA by zaufali — `CA:FALSE` sprawia, że klucz ten nie może być pośrednim urzędem.

## Zadanie 2 — HTTPS w Apache (port 8443, TLS 1.2/1.3)

| próba | wynik | kod curl |
|---|---|---|
| `--cacert /pki/ca.crt https://localhost:8443/` | **HTTP 200** | 0 |
| `https://localhost:8443/` (bez CA) | `000`, *unable to get local issuer certificate (20)* | **60** |
| `--cacert /pki/ca.crt https://127.0.0.1:8443/` | `000`, *no alternative certificate subject name matches target IPv4 address '127.0.0.1'* | **60** |

`s_client … -verify_hostname localhost -verify_return_error`: **TLSv1.3**, TLS_AES_256_GCM_SHA384, `Verification: OK`, `Verified peername: localhost`. Wymuszone TLS 1.2 też działa (200).

Wpis logu: `::1 [02/Dec/2026:12:01:41 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE`

**Co sprawdza klient poza podpisem:** czy łańcuch kończy się na zaufanym CA, czy nazwa, pod którą się łączy, jest w SAN certyfikatu (stąd odrzucenie 127.0.0.1), a także okres ważności i przeznaczenie (EKU serverAuth, CA:FALSE).

## Zadanie 3 — mTLS (port 9443)

`klient.crt`: CN=student-WojakR, wystawca CN=Lab9 CA WojakR, EKU clientAuth; `verify -purpose sslclient` → **klient.crt: OK**. Port 8443 dalej odpowiada 200 bez certyfikatu klienta.

| próba (zawsze `--cacert /pki/ca.crt`) | wynik | kod curl |
|---|---|---|
| bez certyfikatu klienta | odrzucone w uścisku: *tlsv13 alert certificate required* | 56 |
| `klient.crt` / `klient.key` | **HTTP 200** („Strefa mTLS”) | 0 |
| `obce/klient-obcy.crt` (obce CA) | odrzucone w uścisku: *tlsv1 alert unknown ca* | 56 |

Logi (pełne: dowody „Z3. Log serwera”):
- `"GET / HTTP/1.1" 200 TLSv1.3 klient="student-WojakR" weryfikacja=SUCCESS`
- bez certyfikatu: `SSL Library Error: … peer did not return a certificate`
- obce CA: `AH02276: Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne) …]`

**Tożsamość a uprawnienia:** poprawny certyfikat klienta dowodzi tylko, że druga strona ma klucz prywatny przypisany przez zaufane CA do nazwy `student-WojakR` (uwierzytelnienie); to, czy ta tożsamość może czytać dany zasób, jest osobną decyzją autoryzacyjną serwera (np. `Require expr` na CN) — z `SSLVerifyClient require` dostęp ma każdy, komu nasze CA kiedykolwiek wystawiło certyfikat.
