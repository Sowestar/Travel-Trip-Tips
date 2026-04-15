# Problèmes CORS à corriger sur blog.traveltripntips.com (Next.js)

## Problème identifié

L'API `/api/articles/latest` retourne des headers CORS invalides :

```
Access-Control-Allow-Origin: https://seo-migration-prod.preview.emergentagent.com, https://traveltripntips.com
```

**Le problème** : Le navigateur n'accepte qu'**une seule origine** dans ce header, pas plusieurs.

## Solution

Dans votre middleware ou route handler Next.js, vous devez vérifier dynamiquement l'origine et ne retourner qu'une seule valeur :

```typescript
// Dans /api/articles/latest/route.ts (Next.js App Router)

const ALLOWED_ORIGINS = [
  'https://traveltripntips.com',
  'https://seo-migration-prod.preview.emergentagent.com', // Pour dev
];

export async function GET(request: Request) {
  const origin = request.headers.get('origin');
  
  // Vérifier si l'origine est autorisée
  const allowedOrigin = ALLOWED_ORIGINS.includes(origin || '') 
    ? origin 
    : ALLOWED_ORIGINS[0];

  // Headers de réponse
  const headers = {
    'Access-Control-Allow-Origin': allowedOrigin,
    'Access-Control-Allow-Methods': 'GET, OPTIONS',
    'Access-Control-Allow-Headers': 'Accept, Content-Type',
  };

  // Votre logique pour retourner les articles
  const articles = await getLatestArticles();
  
  return Response.json(articles, { headers });
}

// Handler OPTIONS pour preflight
export async function OPTIONS(request: Request) {
  const origin = request.headers.get('origin');
  const allowedOrigin = ALLOWED_ORIGINS.includes(origin || '') 
    ? origin 
    : ALLOWED_ORIGINS[0];

  return new Response(null, {
    headers: {
      'Access-Control-Allow-Origin': allowedOrigin,
      'Access-Control-Allow-Methods': 'GET, OPTIONS',
      'Access-Control-Allow-Headers': 'Accept, Content-Type',
    },
  });
}
```

## Format de réponse attendu

```json
[
  {
    "slug": "article-slug",
    "title": "Titre de l'article",
    "image": "https://url-absolue.com/image.jpg",
    "excerpt": "Description courte...",
    "publishedAt": "2026-01-15T10:00:00Z",
    "category": "Voyage"
  }
]
```

## Test de validation

```bash
# Tester l'API avec curl
curl -H "Origin: https://traveltripntips.com" \
     -H "Accept: application/json" \
     -v "https://blog.traveltripntips.com/api/articles/latest?limit=6"

# Vérifier que Access-Control-Allow-Origin retourne UNE SEULE origine
```
