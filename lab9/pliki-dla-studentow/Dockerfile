FROM httpd:2.4-alpine
RUN apk add --no-cache openssl curl
COPY httpd.conf /usr/local/apache2/conf/httpd.conf
COPY www/ /usr/local/apache2/htdocs/
COPY www-mtls/ /usr/local/apache2/htdocs-mtls/
