# Laboratorium 9 – dowody (pełne wyjścia)

Polecenia: `README.md`. Wyjścia z 2026-12-02, Apache/2.4.69, OpenSSL 3.5.10.
Hasła i klucze prywatne pominięte.

## Z1. Certyfikat CA

```text
> x509 -in ca.crt -noout -subject -issuer -dates -ext "basicConstraints,keyUsage"
subject=CN=Lab9 CA WojakR
issuer=CN=Lab9 CA WojakR
notBefore=Dec  2 12:00:58 2026 GMT
notAfter=Jan  1 12:00:58 2027 GMT
X509v3 Basic Constraints: critical
    CA:TRUE
X509v3 Key Usage: critical
    Certificate Sign, CRL Sign
```

`ca.key` zaczyna się od `-----BEGIN ENCRYPTED PRIVATE KEY-----` (klucz zaszyfrowany hasłem).

## Z1. Certyfikat serwera

```text
> verify -CAfile ca.crt -purpose sslserver serwer.crt
serwer.crt: OK

> x509 -in serwer.crt -noout -text   (skrót – bez klucza publicznego i podpisu)
        Version: 3 (0x2)
        Serial Number: 53:73:3d:2c:b5:85:31:81:9e:41:fa:c4:df:ab:f1:b9:25:55:e8:91
        Signature Algorithm: ecdsa-with-SHA256
        Issuer: CN=Lab9 CA WojakR
        Validity
            Not Before: Dec  2 12:01:03 2026 GMT
            Not After : Jan  1 12:01:03 2027 GMT
        Subject: CN=localhost
        Subject Public Key Info:
            Public Key Algorithm: id-ecPublicKey (256 bit, P-256)
        X509v3 extensions:
            X509v3 Subject Alternative Name:
                DNS:localhost
            X509v3 Extended Key Usage:
                TLS Web Server Authentication
            X509v3 Key Usage: critical
                Digital Signature
            X509v3 Basic Constraints: critical
                CA:FALSE
            X509v3 Subject Key Identifier: 12:A7:81:02:13:01:11:B7:A2:79:80:B0:DB:B2:93:3F:05:70:B3:6E
            X509v3 Authority Key Identifier: BB:1D:82:5B:00:44:B6:1E:17:BD:C1:CD:D5:3D:77:C7:59:B5:A5:5F
```

## Z2. Próby curl na 8443

```text
> curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://localhost:8443/
200
exit=0

> curl -sS -o /dev/null -w "%{http_code}\n" https://localhost:8443/
000
curl: (60) SSL certificate OpenSSL verify result: unable to get local issuer certificate (20)
exit=60

> curl -sS -o /dev/null -w "%{http_code}\n" --cacert /pki/ca.crt https://127.0.0.1:8443/
000
curl: (60) SSL: no alternative certificate subject name matches target IPv4 address '127.0.0.1'
exit=60
```

## Z2. s_client

```text
Connecting to ::1
CONNECTION ESTABLISHED
Protocol version: TLSv1.3
Ciphersuite: TLS_AES_256_GCM_SHA384
Peer certificate: CN=localhost
Hash used: SHA256
Signature type: ecdsa_secp256r1_sha256
Verification: OK
Verified peername: localhost
Negotiated TLS1.3 group: X25519MLKEM768
DONE
```

Dodatkowo `curl --tlsv1.2 --tls-max 1.2 --cacert /pki/ca.crt https://localhost:8443/` → `200`, log: `TLSv1.2`.

## Z2. Log (format `tls`)

```text
::1 [02/Dec/2026:12:01:41 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="-" weryfikacja=NONE
::1 [02/Dec/2026:12:01:52 +0000] "GET / HTTP/1.1" 200 TLSv1.2 klient="-" weryfikacja=NONE
```

## Z3. Certyfikat klienta

```text
> verify -CAfile ca.crt -purpose sslclient klient.crt
klient.crt: OK

> x509 -in klient.crt -noout -subject -issuer -ext "extendedKeyUsage,keyUsage,basicConstraints"
subject=CN=student-WojakR
issuer=CN=Lab9 CA WojakR
X509v3 Extended Key Usage:
    TLS Web Client Authentication
X509v3 Key Usage: critical
    Digital Signature
X509v3 Basic Constraints: critical
    CA:FALSE
```

## Z3. Próby curl na 9443

```text
> curl ... --cacert /pki/ca.crt https://localhost:9443/
000
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A00045C:SSL routines::tlsv13 alert certificate required, errno 0
exit=56

> curl ... --cacert /pki/ca.crt --cert /pki/klient.crt --key /pki/klient.key https://localhost:9443/
200
exit=0
(treść: „Strefa mTLS”)

> curl ... --cacert /pki/ca.crt --cert /pki/obce/klient-obcy.crt --key /pki/obce/klient-obcy.key https://localhost:9443/
000
curl: (56) OpenSSL SSL_read: OpenSSL/3.5.10: error:0A000418:SSL routines::tlsv1 alert unknown ca, errno 0
exit=56
```

Port 8443 nadal bez certyfikatu klienta: `200` (próba Z2 powyżej, po dodaniu vhosta 9443).

## Z3. Log serwera

```text
# brak certyfikatu klienta
[ssl:info] [client ::1:56066] AH02008: SSL library error 1 in handshake (server localhost:443)
[ssl:info] SSL Library Error: error:0A0000C7:SSL routines::peer did not return a certificate -- No CAs known to server for verification?
[ssl:info] [client ::1:56066] AH01998: Connection closed to child 133 with abortive shutdown (server localhost:443)

# własny certyfikat klienta
::1 [02/Dec/2026:12:01:44 +0000] "GET / HTTP/1.1" 200 TLSv1.3 klient="student-WojakR" weryfikacja=SUCCESS

# certyfikat z obcego CA
[ssl:info] [client ::1:56080] AH02276: Certificate Verification: Error (20): unable to get local issuer certificate [subject: CN=klient-obcy / issuer: CN=Obce CA (fikcyjne) / serial: 73DE64320ABDCEA8E25AC55B22D42E1E51399E6B / ...]
[ssl:info] SSL Library Error: error:0A000086:SSL routines::certificate verify failed
[ssl:info] [client ::1:56080] AH01998: Connection closed to child 0 with abortive shutdown (server localhost:443)
```

(„server localhost:443” w logu mod_ssl to tylko nazwa domyślnego `ServerName`; połączenia szły na 9443.)
