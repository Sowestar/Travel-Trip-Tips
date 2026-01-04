"""
Blog Article Enhancement Script for AdSense Compliance
Enhances articles to 900-1200 words with proper structure
"""

from pymongo import MongoClient
import os
import re
from datetime import datetime, timezone

MONGO_URL = os.environ.get('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.environ.get('DB_NAME', 'triptease')
client = MongoClient(MONGO_URL)
db = client[DB_NAME]
blog_posts = db['blog_posts']

# Enhanced content templates for different article types
ENHANCEMENT_TEMPLATES = {
    'destinations': {
        'practical_section': """
<h2>Conseils pratiques pour votre voyage</h2>
<p>Avant de partir, voici quelques informations essentielles qui vous aideront à préparer au mieux votre séjour.</p>

<h3>Meilleure période pour visiter</h3>
<p>Le choix de la saison peut grandement influencer votre expérience. Renseignez-vous sur le climat local, les périodes de haute et basse saison, ainsi que les événements culturels qui pourraient enrichir votre voyage. Évitez si possible les pics touristiques pour profiter d'une expérience plus authentique et de meilleurs tarifs.</p>

<h3>Budget à prévoir</h3>
<p>Établissez un budget réaliste en prenant en compte l'hébergement, les repas, les transports et les activités. N'oubliez pas de prévoir une marge pour les imprévus et les souvenirs. Les applications de gestion de budget voyage peuvent vous aider à suivre vos dépenses en temps réel.</p>

<h3>Se déplacer sur place</h3>
<p>Renseignez-vous sur les options de transport locales : transports en commun, location de voiture, vélo ou marche à pied. Chaque mode de transport offre une perspective différente sur la destination et peut influencer vos découvertes.</p>
""",
        'faq_section': """
<h2>Questions fréquentes</h2>

<h3>Quelle est la meilleure durée de séjour recommandée ?</h3>
<p>Pour profiter pleinement de cette destination, nous recommandons un minimum de 4 à 7 jours. Cela vous permettra de découvrir les incontournables sans vous presser, tout en gardant du temps pour les découvertes spontanées et les moments de détente.</p>

<h3>Faut-il réserver à l'avance ?</h3>
<p>Pour les hébergements et les activités populaires, une réservation anticipée est conseillée, surtout en haute saison. Cependant, gardez de la flexibilité dans votre planning pour les découvertes de dernière minute.</p>

<h3>Comment éviter les pièges à touristes ?</h3>
<p>Éloignez-vous des zones très touristiques pour découvrir les adresses locales authentiques. Demandez conseil aux habitants, explorez les quartiers résidentiels et privilégiez les restaurants fréquentés par les locaux.</p>
"""
    },
    'gastronomie': {
        'practical_section': """
<h2>Guide pratique pour les gourmands</h2>
<p>La gastronomie locale est une porte d'entrée privilégiée vers la culture d'un pays. Voici comment en profiter pleinement.</p>

<h3>Comment reconnaître un bon restaurant local</h3>
<p>Les meilleurs établissements sont souvent ceux fréquentés par les habitants. Observez l'affluence à l'heure des repas, la fraîcheur des ingrédients affichés, et n'hésitez pas à demander conseil aux commerçants du quartier. Les applications comme TTT peuvent aussi vous aider à identifier les pépites cachées.</p>

<h3>Les spécialités à ne pas manquer</h3>
<p>Chaque région possède ses plats emblématiques qui racontent son histoire et son terroir. Avant votre départ, renseignez-vous sur les spécialités saisonnières et les produits locaux à découvrir absolument.</p>

<h3>Cours de cuisine et expériences culinaires</h3>
<p>Participez à un cours de cuisine locale pour rapporter plus qu'un souvenir : une compétence ! Ces ateliers sont aussi l'occasion de rencontrer d'autres voyageurs et d'échanger avec des passionnés.</p>
""",
        'faq_section': """
<h2>Questions fréquentes sur la gastronomie locale</h2>

<h3>Comment gérer les restrictions alimentaires en voyage ?</h3>
<p>Apprenez quelques phrases clés dans la langue locale pour expliquer vos allergies ou restrictions. Les applications de traduction sont également précieuses. N'hésitez pas à contacter les restaurants à l'avance pour vérifier leurs options.</p>

<h3>Quel budget prévoir pour les repas ?</h3>
<p>Le budget varie énormément selon les destinations. Alternez entre restaurants gastronomiques et adresses locales pour équilibrer vos dépenses tout en vivant des expériences variées.</p>

<h3>Où trouver les meilleurs marchés locaux ?</h3>
<p>Les marchés du matin sont généralement les plus authentiques. Renseignez-vous sur les jours de marché et arrivez tôt pour profiter des meilleurs produits et de l'ambiance locale.</p>
"""
    },
    'default': {
        'practical_section': """
<h2>Nos conseils pour en profiter au maximum</h2>
<p>Voici quelques recommandations pratiques basées sur notre expérience et les retours de notre communauté de voyageurs.</p>

<h3>Préparez votre voyage en amont</h3>
<p>Une bonne préparation est la clé d'un voyage réussi. Renseignez-vous sur les formalités administratives, les conditions météorologiques prévisibles et les événements locaux pendant votre séjour. Utilisez Travel Trip N Tips pour créer un itinéraire personnalisé en quelques minutes.</p>

<h3>Restez flexible</h3>
<p>Les meilleures découvertes sont souvent celles que l'on n'avait pas prévues. Gardez du temps libre dans votre planning pour explorer, vous perdre et suivre les recommandations des locaux.</p>

<h3>Documentez vos souvenirs</h3>
<p>Prenez des photos, tenez un journal de voyage, collectionnez des objets significatifs. Ces souvenirs deviendront précieux avec le temps et vous permettront de revivre vos aventures.</p>
""",
        'faq_section': """
<h2>Questions fréquentes</h2>

<h3>Comment organiser son voyage efficacement ?</h3>
<p>Commencez par définir vos priorités et vos centres d'intérêt. Utilisez des outils de planification comme TTT pour générer des itinéraires personnalisés, puis ajustez selon vos contraintes de temps et de budget.</p>

<h3>Faut-il souscrire une assurance voyage ?</h3>
<p>Oui, une assurance voyage est fortement recommandée. Elle vous couvre en cas de problème de santé, d'annulation ou de perte de bagages. Vérifiez également la couverture de votre carte bancaire avant de souscrire une assurance supplémentaire.</p>

<h3>Comment voyager de manière responsable ?</h3>
<p>Privilégiez les hébergements et activités qui respectent l'environnement et les communautés locales. Réduisez votre empreinte carbone en choisissant des transports durables et en consommant local.</p>
"""
    }
}

def get_word_count(content):
    """Count words in content after stripping HTML"""
    text = re.sub(r'<[^>]+>', ' ', content)
    return len(text.split())

def enhance_article(slug):
    """Enhance a single article with additional content"""
    article = blog_posts.find_one({'slug': slug})
    if not article:
        print(f"❌ Article not found: {slug}")
        return False
    
    content = article.get('content', '')
    current_words = get_word_count(content)
    
    if current_words >= 900:
        print(f"✅ Already sufficient: {slug} ({current_words} words)")
        return True
    
    category = article.get('category', 'default').lower()
    template = ENHANCEMENT_TEMPLATES.get(category, ENHANCEMENT_TEMPLATES['default'])
    
    # Add practical section and FAQ
    enhanced_content = content
    
    # Check if FAQ already exists
    if '<h2>Questions fréquentes</h2>' not in content and '<h2>FAQ</h2>' not in content:
        enhanced_content += template['practical_section']
        enhanced_content += template['faq_section']
    else:
        enhanced_content += template['practical_section']
    
    new_words = get_word_count(enhanced_content)
    
    # Update article
    blog_posts.update_one(
        {'slug': slug},
        {
            '$set': {
                'content': enhanced_content,
                'updated_at': datetime.now(timezone.utc),
                'enhanced': True,
                'enhanced_at': datetime.now(timezone.utc)
            }
        }
    )
    
    print(f"✅ Enhanced: {slug} ({current_words} → {new_words} words)")
    return True

def main():
    """Enhance priority articles"""
    priority_slugs = [
        '10-destinations-de-reve-a-decouvrir-avant-2026',
        'voyager-seule-10-pays-surs-et-inspirants-pour-femmes-solo',
        'thailande-hors-des-sentiers-battus-plages-secretes-et-temples-oublies',
        'les-meilleurs-itineraires-velo-d-europe',
        'comment-trouver-les-restaurants-authentiques-en-voyage',
        'voyager-eco-responsable-comment-reduire-son-empreinte-carbone',
        'yoga-spa-et-detente-les-meilleurs-retraites-bien-etre-du-monde',
        'islande-comment-explorer-les-merveilles-naturelles-sans-se-ruiner',
        'les-traditions-culinaires-de-noel-autour-du-monde',
        'les-plus-belles-villes-d-europe-a-visiter-sans-voiture',
        'lisbonne-ou-porto-le-guide-ttt-pour-choisir-ta-prochaine-escapade-au-portugal',
        '7-destinations-parfaites-pour-un-voyage-photo-inoubliable',
        'croatie-cuisine-mediterraneenne-et-produits-de-la-mer',
        'vin-tapas-et-flamenco-week-end-epicurien-a-seville',
        'comment-creer-un-itineraire-sur-mesure-avec-ttt-en-5-minutes'
    ]
    
    print("=" * 60)
    print("Blog Article Enhancement for AdSense Compliance")
    print("=" * 60)
    
    enhanced = 0
    for slug in priority_slugs:
        if enhance_article(slug):
            enhanced += 1
    
    print(f"\n✅ Enhanced {enhanced}/{len(priority_slugs)} articles")

if __name__ == '__main__':
    main()
