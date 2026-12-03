#!/bin/bash
# Installation complète sur un serveur Ubuntu 24.04 neuf (appelé par le script de démarrage EC2).
# Le dépôt doit déjà être cloné dans /opt/mefa/app.
set -euxo pipefail

# Mémoire d'échange de 2 Go : la compilation d'Angular en a besoin sur une petite machine.
if ! swapon --show | grep -q /swapfile; then
  fallocate -l 2G /swapfile
  chmod 600 /swapfile
  mkswap /swapfile
  swapon /swapfile
  echo '/swapfile none swap sw 0 0' >> /etc/fstab
fi

export DEBIAN_FRONTEND=noninteractive
apt-get update
apt-get install -y docker.io docker-compose-v2 git openssl curl
systemctl enable --now docker

D=/opt/mefa/app/deploy
chmod +x "$D"/demarrer.sh "$D"/mefa-cle "$D"/mefa-maj "$D"/mefa-logs
ln -sf "$D/mefa-cle" /usr/local/bin/mefa-cle
ln -sf "$D/mefa-maj" /usr/local/bin/mefa-maj
ln -sf "$D/mefa-logs" /usr/local/bin/mefa-logs

cp "$D/mefa.service" /etc/systemd/system/mefa.service
systemctl daemon-reload
systemctl enable mefa.service

"$D/demarrer.sh"
