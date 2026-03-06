"""
🔄 SEO REDIRECT MAPPING - Source de vérité unique pour les redirections blog
============================================================================

Ce fichier centralise toutes les règles de redirection pour la migration SEO
de l'ancien blog vers le nouveau blog Next.js.

Structure:
- LEGACY_TO_NEW_MAPPING: old URL pattern -> new URL (301)
- GONE_URLS: URLs qui n'ont pas d'équivalent (410 Gone)
- BLOG_BASE_URL: URL de base du nouveau blog

Règles:
1. Jamais de redirection vers la homepage en masse
2. 301 pour les URLs avec équivalent exact
3. 410 pour les URLs obsolètes sans équivalent
4. Pas de chaînes de redirection

Auteur: Emergent AI
Date: Mars 2026
"""

from typing import Optional, Dict, List, Tuple
from enum import Enum
import re

# ============================================================================
# CONFIGURATION
# ============================================================================

# URL de base du nouveau blog Next.js
NEW_BLOG_BASE_URL = "https://blog.traveltripntips.com"

# URL de base de l'ancien site principal
OLD_SITE_BASE_URL = "https://traveltripntips.com"


class RedirectAction(Enum):
    """Actions possibles pour une URL"""
    REDIRECT_301 = "301"      # Redirection permanente vers nouvelle URL
    GONE_410 = "410"          # Contenu supprimé définitivement
    NOT_FOUND_404 = "404"     # Pas trouvé (fallback)
    PASS = "pass"             # Pas de redirection, laisser passer


# ============================================================================
# MAPPING DES REDIRECTIONS - SOURCE DE VÉRITÉ
# ============================================================================

# Pattern: ancien slug -> nouveau slug
# Si le nouveau slug est None, l'URL retournera 410 Gone
LEGACY_SLUG_MAPPING: Dict[str, Optional[str]] = {
    # Articles migrés avec nouveau slug
    # Format: "ancien-slug": "nouveau-slug"
    
    # Exemples de redirections 301 (à remplir avec vos vrais articles)
    # "old-article-slug": "new-article-slug",
    # "mon-ancien-article": "mon-nouvel-article",
    
    # Articles supprimés (410 Gone) - slug -> None
    # "article-obsolete": None,
    # "ancien-contenu-retire": None,
}

# Patterns regex pour les anciennes URLs à rediriger
# Format: (regex_pattern, nouveau_chemin ou None pour 410)
LEGACY_URL_PATTERNS: List[Tuple[str, Optional[str]]] = [
    # Ancien format /blog/article/UUID -> nouveau format /blog/SLUG
    # Ces patterns seront utilisés pour détecter les anciennes URLs
    
    # Pattern UUID (ancien système)
    # (r'^/blog/article/([a-f0-9-]{36})$', None),  # UUID sans mapping -> 410
    
    # Pattern date (si ancien blog utilisait des dates)
    # (r'^/blog/(\d{4})/(\d{2})/(.+)$', r'/blog/\3'),  # Garde juste le slug
]

# URLs spécifiques à marquer comme 410 Gone (sans équivalent)
GONE_URLS: List[str] = [
    # Ajouter ici les anciennes URLs qui n'ont plus d'équivalent
    # "/blog/old-category/deprecated-article",
    # "/blog/archive/old-content",
]

# Anciennes catégories/tags qui n'existent plus
DEPRECATED_PATTERNS: List[str] = [
    # r'^/blog/category/(.+)$',  # Anciennes pages de catégorie
    # r'^/blog/tag/(.+)$',       # Anciennes pages de tag
    # r'^/blog/author/(.+)$',    # Pages auteur supprimées
]


# ============================================================================
# FONCTIONS DE RÉSOLUTION
# ============================================================================

def normalize_slug(slug: str) -> str:
    """Normalise un slug (lowercase, trim, etc.)"""
    if not slug:
        return ""
    return slug.lower().strip().strip('/')


def get_redirect_for_legacy_url(path: str) -> Tuple[RedirectAction, Optional[str]]:
    """
    Détermine l'action de redirection pour une ancienne URL.
    
    Args:
        path: Chemin de l'URL (ex: "/blog/mon-article")
    
    Returns:
        Tuple (action, new_url ou None)
        - (REDIRECT_301, "https://blog.traveltripntips.com/blog/new-slug")
        - (GONE_410, None)
        - (PASS, None) si pas de redirection nécessaire
    """
    path = path.strip()
    
    # 1. Vérifier les URLs explicitement Gone
    if path in GONE_URLS:
        return (RedirectAction.GONE_410, None)
    
    # 2. Vérifier les patterns deprecated
    for pattern in DEPRECATED_PATTERNS:
        if re.match(pattern, path):
            return (RedirectAction.GONE_410, None)
    
    # 3. Extraire le slug si c'est une URL de type /blog/SLUG
    blog_match = re.match(r'^/blog/([^/]+)/?$', path)
    if blog_match:
        old_slug = normalize_slug(blog_match.group(1))
        
        # Vérifier le mapping explicite
        if old_slug in LEGACY_SLUG_MAPPING:
            new_slug = LEGACY_SLUG_MAPPING[old_slug]
            if new_slug is None:
                return (RedirectAction.GONE_410, None)
            else:
                new_url = f"{NEW_BLOG_BASE_URL}/blog/{new_slug}"
                return (RedirectAction.REDIRECT_301, new_url)
        
        # Si pas dans le mapping, rediriger vers le même slug sur le nouveau blog
        # (le nouveau blog gérera le 404 si l'article n'existe pas)
        new_url = f"{NEW_BLOG_BASE_URL}/blog/{old_slug}"
        return (RedirectAction.REDIRECT_301, new_url)
    
    # 4. Vérifier les patterns regex
    for pattern, replacement in LEGACY_URL_PATTERNS:
        match = re.match(pattern, path)
        if match:
            if replacement is None:
                return (RedirectAction.GONE_410, None)
            else:
                new_path = re.sub(pattern, replacement, path)
                new_url = f"{NEW_BLOG_BASE_URL}{new_path}"
                return (RedirectAction.REDIRECT_301, new_url)
    
    # 5. Redirection de /blog vers la homepage du blog
    if path == '/blog' or path == '/blog/':
        return (RedirectAction.REDIRECT_301, NEW_BLOG_BASE_URL)
    
    # 6. Pas de règle trouvée - laisser passer
    return (RedirectAction.PASS, None)


def get_canonical_url(slug: str) -> str:
    """
    Retourne l'URL canonique pour un article.
    
    Args:
        slug: Slug de l'article
    
    Returns:
        URL canonique absolue
    """
    return f"{NEW_BLOG_BASE_URL}/blog/{normalize_slug(slug)}"


def get_all_redirects() -> List[Dict]:
    """
    Retourne la liste complète des redirections configurées.
    Utile pour générer un rapport.
    
    Returns:
        Liste de dicts avec old_url, new_url, action
    """
    redirects = []
    
    # Ajouter les mappings de slug
    for old_slug, new_slug in LEGACY_SLUG_MAPPING.items():
        old_url = f"{OLD_SITE_BASE_URL}/blog/{old_slug}"
        if new_slug is None:
            redirects.append({
                "old_url": old_url,
                "new_url": None,
                "action": "410"
            })
        else:
            new_url = f"{NEW_BLOG_BASE_URL}/blog/{new_slug}"
            redirects.append({
                "old_url": old_url,
                "new_url": new_url,
                "action": "301"
            })
    
    # Ajouter les URLs Gone
    for path in GONE_URLS:
        redirects.append({
            "old_url": f"{OLD_SITE_BASE_URL}{path}",
            "new_url": None,
            "action": "410"
        })
    
    return redirects


# ============================================================================
# VALIDATION
# ============================================================================

def validate_no_redirect_chains() -> List[str]:
    """
    Vérifie qu'il n'y a pas de chaînes de redirection.
    
    Returns:
        Liste des erreurs trouvées
    """
    errors = []
    
    all_new_slugs = set(v for v in LEGACY_SLUG_MAPPING.values() if v is not None)
    all_old_slugs = set(LEGACY_SLUG_MAPPING.keys())
    
    # Un nouveau slug ne doit pas être aussi un ancien slug (chaîne)
    chains = all_new_slugs & all_old_slugs
    for slug in chains:
        errors.append(f"Chaîne de redirection détectée: {slug} est à la fois source et destination")
    
    return errors


def validate_no_homepage_redirects() -> List[str]:
    """
    Vérifie qu'aucune redirection ne pointe vers la homepage.
    
    Returns:
        Liste des erreurs trouvées
    """
    errors = []
    
    for old_slug, new_slug in LEGACY_SLUG_MAPPING.items():
        if new_slug in ('', '/', 'index', 'home'):
            errors.append(f"Redirection vers homepage détectée: {old_slug} -> {new_slug}")
    
    return errors


# ============================================================================
# EXPORT POUR TESTS
# ============================================================================

if __name__ == "__main__":
    # Test de la fonction de redirection
    test_urls = [
        "/blog",
        "/blog/",
        "/blog/mon-article",
        "/blog/article-inexistant",
    ]
    
    print("=== Test des redirections ===\n")
    for url in test_urls:
        action, new_url = get_redirect_for_legacy_url(url)
        print(f"  {url}")
        print(f"    -> Action: {action.value}")
        print(f"    -> New URL: {new_url}\n")
    
    # Validation
    print("=== Validation ===\n")
    chain_errors = validate_no_redirect_chains()
    homepage_errors = validate_no_homepage_redirects()
    
    if not chain_errors and not homepage_errors:
        print("  ✅ Aucune erreur de configuration")
    else:
        for err in chain_errors + homepage_errors:
            print(f"  ❌ {err}")
