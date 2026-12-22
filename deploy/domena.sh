#!/usr/bin/env bash
# Podpina własną domenę do działającego serwera Blask i włącza HTTPS.
# Uruchom na serwerze:  bash domena.sh blaskceny.pl
# Warunek: rekordy A domeny (@ i www) wskazują już na ten serwer.
set -euo pipefail
D="${1:?podaj domenę, np. bash domena.sh blaskceny.pl}"
ROOT="${2:-/var/www/html}"
[ -f "$ROOT/index.html" ] || { echo "Nie widzę strony w $ROOT. Podaj właściwy katalog jako drugi argument."; exit 1; }

IP=$(curl -4 -fsS https://api.ipify.org)
for h in "$D" "www.$D"; do
  A=$(getent ahostsv4 "$h" | awk 'NR==1{print $1}' || true)
  if [ "$A" != "$IP" ]; then
    echo "DNS jeszcze nie gotowy: $h wskazuje na '${A:-nic}', a serwer ma adres $IP."
    echo "Popraw rekord A w cyberFolks albo spróbuj ponownie za godzinę. Nic nie zmieniłem."
    exit 1
  fi
done

CONF="/etc/nginx/sites-available/$D"
if [ ! -f "$CONF" ]; then
  sudo tee "$CONF" >/dev/null <<NGINX
server {
    listen 80;
    listen [::]:80;
    server_name $D www.$D;
    root $ROOT;
    index index.html;
    location / { try_files \$uri \$uri/ /index.html; }
    gzip on; gzip_types text/css application/javascript image/svg+xml;
}
NGINX
fi
sudo ln -sf "$CONF" "/etc/nginx/sites-enabled/$D"
sudo nginx -t && sudo systemctl reload nginx
sudo certbot --nginx -d "$D" -d "www.$D" --redirect
echo "Gotowe: https://$D"
