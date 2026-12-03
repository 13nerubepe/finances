"""Connexion à Claude (Anthropic), partagée par l'explication des pics, l'assistant et sa mémoire.

Réglages lus dans rest-finance/.env :
- CLAUDE_API_KEY : clé de l'API Claude (obligatoire) ;
- ENPOINT : adresse de l'API, facultative (vide = adresse officielle d'Anthropic) ;
- CLAUDE_MODELE : modèle utilisé, facultatif (par défaut claude-sonnet-5-5).
  Sur Microsoft Foundry, c'est le nom du déploiement.
"""

import os

import anthropic
from langchain_anthropic import ChatAnthropic

MODELE = os.getenv("CLAUDE_MODELE", "").strip() or "claude-sonnet-5-5"
MAX_TOKENS = 16000


class CleClaudeAbsente(ValueError):
    """CLAUDE_API_KEY n'est pas renseignée dans rest-finance/.env."""


def cle_api():
    cle = os.getenv("CLAUDE_API_KEY", "").strip()
    if not cle:
        raise CleClaudeAbsente("Clé CLAUDE_API_KEY absente de rest-finance/.env.")
    return cle


def adresse_api():
    """Adresse de base de l'API (variable ENPOINT), ou None pour l'adresse officielle.
    Le SDK ajoute lui-même /v1/messages : on retire ce suffixe s'il a été recopié dans ENPOINT."""
    adresse = os.getenv("ENPOINT", "").strip().rstrip("/")
    for suffixe in ("/v1/messages", "/v1"):
        if adresse.endswith(suffixe):
            adresse = adresse[: -len(suffixe)]
    return adresse or None


def client():
    """Client du SDK Anthropic."""
    return anthropic.Anthropic(api_key=cle_api(), base_url=adresse_api())


def modele_langchain():
    """Modèle Claude pour l'agent LangChain."""
    return ChatAnthropic(model=MODELE, api_key=cle_api(), base_url=adresse_api(), max_tokens=MAX_TOKENS)


def texte_reponse(reponse):
    """Texte de la réponse : la recherche web découpe la réponse en plusieurs blocs de texte."""
    if reponse.stop_reason == "refusal":
        raise RuntimeError("Claude a refusé de répondre à cette demande.")
    return "".join(bloc.text for bloc in reponse.content if bloc.type == "text").strip()
