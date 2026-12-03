import math

from marches.models import IndicateurJournalier

from .claude import MAX_TOKENS, MODELE, client, texte_reponse
from .models import Explication
from actualites.services.rss_collector import collecter_pour_pic

# Recherche web exécutée côté serveur : complète les articles RSS.
# Version de base de l'outil : la seule disponible sur Microsoft Foundry (hébergé sur Azure), valable partout.
RECHERCHE_WEB = {"type": "web_search_20250305", "name": "web_search", "max_uses": 3}
MAX_REPRISES = 3  # reprises d'un tour mis en pause par la recherche web (stop_reason "pause_turn")

TYPES_PIC = {
    "specifique": "propre à l'actif : le mouvement du marché ne l'explique pas",
    "systemique": "lié au marché : l'indice de référence a bougé dans le même sens",
}


def pourcentage(log_rendement):
    """Convertit un log-rendement en variation en % (ex. 0.05 -> 5.13)."""
    return round((math.exp(log_rendement) - 1) * 100, 2)

def articles_du_pic(pic):
    """Articles rattachés au pic ; si aucun, on les collecte d'abord sur Google News."""
    if not pic.articles.exists():
        try:
            collecter_pour_pic(pic)
        except OSError:
            pass  # Google News indisponible : Claude complétera avec sa recherche web
    return pic.articles.select_related("source")[:10]

def construire_prompt(pic, articles):
    actif = pic.actif
    if pic.est_pic:
        lignes = [f"Actif : {actif.nom} ({actif.symbole}), pic de volatilité du {pic.date:%d/%m/%Y}."]
    else:
        lignes = [f"Actif : {actif.nom} ({actif.symbole}), journée du {pic.date:%d/%m/%Y} (mouvement non exceptionnel)."]
    if pic.rendement is not None:
        variation = f"- Variation du jour : {pourcentage(pic.rendement)} %"
        if pic.z is not None:
            variation += f", soit {pic.z:.1f} fois la volatilité habituelle"
        lignes.append(variation + ".")
    if pic.gap is not None:
        lignes.append(f"- Écart à l'ouverture (gap) : {pourcentage(pic.gap)} %.")
    if pic.z_volume is not None:
        lignes.append(f"- Volume anormal (z) : {pic.z_volume:.1f} (0 = volume habituel).")
    if pic.type_pic:
        lignes.append(f"- Type de pic : {TYPES_PIC[pic.type_pic]}.")
    if actif.indice_reference:
        indice = IndicateurJournalier.objects.filter(actif=actif.indice_reference, date=pic.date).first()
        if indice and indice.rendement is not None:
            lignes.append(f"- Indice {actif.indice_reference.symbole} le même jour : {pourcentage(indice.rendement)} %.")

    if articles:
        lignes.append("\nArticles publiés autour de cette date :")
        for article in articles:
            lignes.append(f"- {article.titre} ({article.source.nom}) : {article.lien}")
    else:
        lignes.append("\nAucun article en base pour cette date.")

    lignes.append(
        "\nExplique en français, en 5 phrases maximum, la cause la plus probable de ce mouvement "
        "(si la journée était calme, dis-le et cite ce qui a pu rythmer le marché). "
        "Appuie-toi d'abord sur les articles fournis, complète avec une recherche web sur cette date précise. "
        "N'invente aucun chiffre. Si aucune cause claire n'apparaît, dis-le."
    )
    return "\n".join(lignes)


def extraire_sources(contenu):
    """Pages web citées par Claude dans sa réponse (citations de la recherche web)."""
    sources = []
    for bloc in contenu:
        for citation in getattr(bloc, "citations", None) or []:
            url = getattr(citation, "url", None)
            if url and url not in [s["url"] for s in sources]:
                sources.append({"titre": getattr(citation, "title", None) or url, "url": url})
    return sources


def demander_a_claude(prompt):
    """Envoie le prompt avec la recherche web ; reprend le tour si le serveur l'a mis en pause."""
    messages = [{"role": "user", "content": prompt}]
    claude = client()
    for _ in range(MAX_REPRISES + 1):
        reponse = claude.messages.create(
            model=MODELE, max_tokens=MAX_TOKENS, tools=[RECHERCHE_WEB], messages=messages
        )
        if reponse.stop_reason != "pause_turn":
            return reponse
        messages = [messages[0], {"role": "assistant", "content": reponse.content}]
    return reponse


def expliquer_pic(pic):
    """Renvoie l'explication du pic : lue en base si elle existe, sinon demandée à Claude puis enregistrée."""
    deja_faite = Explication.objects.filter(pic=pic).first()
    if deja_faite:
        return deja_faite

    articles = list(articles_du_pic(pic))
    reponse = demander_a_claude(construire_prompt(pic, articles))
    texte = texte_reponse(reponse)
    if not texte:  # réponse vide : on n'enregistre rien, l'appel pourra être retenté
        raise RuntimeError(f"Réponse vide de Claude pour {pic.actif.symbole} le {pic.date}")
    sources = [{"titre": a.titre, "url": a.lien} for a in articles]
    for source in extraire_sources(reponse.content):
        if source["url"] not in [s["url"] for s in sources]:
            sources.append(source)
    return Explication.objects.create(pic=pic, texte=texte, sources=sources, modele=MODELE)
