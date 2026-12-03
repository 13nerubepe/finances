#!/bin/bash
# Démarre ou redémarre MEFA sur le serveur.
# - complète /opt/mefa/secrets.env (clé Django et mot de passe PostgreSQL générés une fois pour toutes) ;
# - choisit le domaine : contenu de /opt/mefa/domaine s'il existe, sinon <ip-publique>.sslip.io ;
# - construit et lance les conteneurs (Caddy obtient le certificat HTTPS tout seul).
set -euo pipefail

BASE=/opt/mefa
APP="$BASE/app"
SECRETS="$BASE/secrets.env"

[ "$(id -u)" = 0 ] || exec sudo "$0" "$@"

umask 077
touch "$SECRETS"
grep -q '^CLAUDE_API_KEY=' "$SECRETS" || echo "CLAUDE_API_KEY=" >> "$SECRETS"
grep -q '^ENPOINT=' "$SECRETS" || echo "ENPOINT=" >> "$SECRETS"
grep -q '^DJANGO_SECRET_KEY=' "$SECRETS" || echo "DJANGO_SECRET_KEY=$(openssl rand -hex 32)" >> "$SECRETS"
grep -q '^POSTGRES_PASSWORD=' "$SECRETS" || echo "POSTGRES_PASSWORD=$(openssl rand -hex 24)" >> "$SECRETS"

if [ -s "$BASE/domaine" ]; then
  DOMAIN=$(tr -d '[:space:]' < "$BASE/domaine")
else
  TOKEN=$(curl -sf -X PUT http://169.254.169.254/latest/api/token -H 'X-aws-ec2-metadata-token-ttl-seconds: 60')
  IP=$(curl -sf -H "X-aws-ec2-metadata-token: $TOKEN" http://169.254.169.254/latest/meta-data/public-ipv4)
  DOMAIN="${IP//./-}.sslip.io"
fi
echo "DOMAIN=$DOMAIN" > "$BASE/runtime.env"

cd "$APP/deploy"
docker compose --env-file "$SECRETS" --env-file "$BASE/runtime.env" up -d --build --remove-orphans
docker image prune -f >/dev/null 2>&1 || true

if grep -q '^CLAUDE_API_KEY=.\+' "$SECRETS"; then
  echo "Clé API : renseignée."
else
  echo "Clé API : absente. Lancez 'sudo mefa-cle' pour la saisir."
fi
echo "MEFA est en ligne : https://$DOMAIN"
