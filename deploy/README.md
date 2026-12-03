# Mise en ligne sur AWS (EC2)

Une seule machine Ubuntu 24.04 fait tourner quatre conteneurs Docker :

| Conteneur | Rôle |
|---|---|
| `web` | Caddy : interface Angular compilée, HTTPS automatique (Let's Encrypt), relais vers l'API |
| `api` | Django + Gunicorn (migrations et fichiers statiques au démarrage) |
| `planificateur` | `manage.py lancer_planificateur` (cours, indicateurs, RSS) |
| `db` | PostgreSQL 17 |

## Seule variable à fournir : la clé de l'API Claude

```bash
sudo mefa-cle      # demande CLAUDE_API_KEY (sans l'afficher) et, facultativement, ENPOINT, puis relance l'application
```

`ENPOINT` (adresse de l'API) reste vide pour l'adresse officielle d'Anthropic ; on la renseigne pour une passerelle
(Microsoft Foundry par exemple). Pour changer de modèle : ajouter `CLAUDE_MODELE=...` dans `/opt/mefa/secrets.env`,
puis `sudo /opt/mefa/app/deploy/demarrer.sh`.

Le reste est généré automatiquement dans `/opt/mefa/secrets.env` (clé secrète Django, mot de passe PostgreSQL).

## Adresse du site

Par défaut : `https://<ip-publique-avec-des-tirets>.sslip.io` (ex. `https://13-38-1-2.sslip.io`).
Pour un vrai nom de domaine : faire pointer le domaine vers l'IP élastique, puis

```bash
echo mondomaine.com | sudo tee /opt/mefa/domaine && sudo /opt/mefa/app/deploy/demarrer.sh
```

## Commandes utiles sur le serveur

| Commande | Effet |
|---|---|
| `sudo mefa-cle` | Saisir ou changer la clé API |
| `sudo mefa-maj` | Récupérer la dernière version de la branche et relancer |
| `sudo mefa-logs` | Journaux de tous les conteneurs (`sudo mefa-logs planificateur` pour un seul) |

## Installation d'un nouveau serveur

Script de démarrage (« User data ») de l'instance EC2 :

```bash
#!/bin/bash
apt-get update && apt-get install -y git
git clone -b feature/claude-sonnet https://github.com/13nerubepe/finances /opt/mefa/app
bash /opt/mefa/app/deploy/installer.sh
```

Groupe de sécurité : ports 80 et 443 ouverts à tous, 22 pour EC2 Instance Connect.
