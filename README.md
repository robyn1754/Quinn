# QUINN 1.0 — prototype avec backend

## Contenu
- Interface web responsive en français.
- Profil comportemental QUINN intégré au prompt système.
- API Python FastAPI.
- Mémoire SQLite avec ajout, consultation et suppression.
- Les souvenirs marqués sensibles demandent une confirmation côté interface et côté serveur.
- Les souvenirs sensibles ne sont PAS envoyés au modèle IA par défaut.
- Synthèse vocale du navigateur pour lire les réponses (si disponible).

## Lancer en local
Prérequis : Python 3.10+ sur un ordinateur ou un environnement Python cloud.
1. Décompresser l'archive.
2. Installer les dépendances : `pip install -r requirements.txt`
3. Copier `.env.example` vers `.env`.
4. Pour activer un modèle, configurer `OPENAI_API_KEY`, `OPENAI_MODEL` et éventuellement `OPENAI_BASE_URL` dans `.env`.
5. Lancer : `uvicorn server:app --host 0.0.0.0 --port 8000`
6. Ouvrir `http://127.0.0.1:8000`.

## Depuis Android uniquement
Tu peux déposer ce projet dans un environnement de développement cloud compatible Python, ouvrir le terminal intégré et suivre les étapes ci-dessus. L'environnement et ses offres gratuites peuvent changer ; vérifie les limites avant d'y mettre des données personnelles.

## Sécurité et limites à connaître
- Ne mets JAMAIS une clé API dans `static/index.html` ou dans le JavaScript.
- N'expose pas le serveur publiquement sans authentification, HTTPS et protections adaptées. Cette version est un prototype personnel et n'a pas encore d'authentification.
- La base SQLite est stockée sur le disque du serveur. Si l'hébergeur détruit le disque éphémère, la mémoire peut être perdue.
- Les souvenirs sensibles sont conservés sur le serveur si tu les ajoutes, mais ne sont pas transmis au modèle par défaut.
- Pas de synchronisation multi-utilisateur, pas d'avatar 3D réaliste, pas de clonage vocal, pas d'autonomie en arrière-plan.
- Les coûts et limites du fournisseur IA dépendent de son offre. Aucun usage API n'est garanti gratuit ou illimité.
