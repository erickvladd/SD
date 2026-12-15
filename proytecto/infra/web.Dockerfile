FROM caddy:2.11
COPY infra/Caddyfile /etc/caddy/Caddyfile
COPY frontend /srv
