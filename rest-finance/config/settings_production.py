"""Réglages de mise en ligne (utilisés par le déploiement Docker, voir deploy/).

Reprend config/settings.py et y ajoute ce qu'il faut derrière le proxy HTTPS (Caddy).
En développement, rien ne change : manage.py utilise toujours config.settings.
"""

from .settings import *  # noqa: F401,F403
from .settings import ALLOWED_HOSTS, BASE_DIR, CORS_ALLOWED_ORIGINS

DEBUG = False

# Fichiers statiques de l'admin et de la doc de l'API, servis par Caddy.
STATIC_URL = '/static/'
STATIC_ROOT = BASE_DIR / 'staticfiles'

# Caddy termine le HTTPS et transmet la requête en HTTP au conteneur de l'API.
SECURE_PROXY_SSL_HEADER = ('HTTP_X_FORWARDED_PROTO', 'https')
SESSION_COOKIE_SECURE = True
CSRF_COOKIE_SECURE = True

_origines = [f'https://{hote}' for hote in ALLOWED_HOSTS if hote not in ('localhost', '127.0.0.1', 'api')]
CSRF_TRUSTED_ORIGINS = _origines
CORS_ALLOWED_ORIGINS = [*CORS_ALLOWED_ORIGINS, *_origines]

LOGGING = {
    'version': 1,
    'disable_existing_loggers': False,
    'handlers': {'console': {'class': 'logging.StreamHandler'}},
    'root': {'handlers': ['console'], 'level': 'WARNING'},
}
