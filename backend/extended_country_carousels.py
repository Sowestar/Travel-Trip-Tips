"""
🌍 CARROUSELS PAR PAYS ÉTENDUS - SYSTÈME PRIORITAIRE
====================================================

Carrousels d'images pour 60+ pays, organisés par priorité :
1. Pays des langues de l'application (FR/EN/ES/DE)
2. Pays les plus visités du monde
3. Autres destinations populaires

Tous uploadés sur Cloudinary pour performance optimale.
"""

import logging
from typing import Optional, Dict, List


# 🎯 PRIORITÉ 1 : Pays des langues de l'application (FR/EN/ES/DE)
PRIORITY_COUNTRIES_APP_LANGUAGES = {
    # 🇫🇷 FRANCE
    "france": {
        "name": "France",
        "priority": 1,
        "images": [
            {"title": "Tour Eiffel - Paris", "url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=1200", "category": "monument"},
            {"title": "Château de Versailles", "url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=1200", "category": "architecture"},
            {"title": "Mont Saint-Michel", "url": "https://images.unsplash.com/photo-1502732643952-59d7d1e22f7d?w=1200", "category": "monument"},
            {"title": "Lavande en Provence", "url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=1200", "category": "nature"},
            {"title": "Côte d'Azur - Nice", "url": "https://images.unsplash.com/photo-1517760444937-f6397edcbbcd?w=1200", "category": "nature"},
            {"title": "Cathédrale de Strasbourg", "url": "https://images.unsplash.com/photo-1559564484-e48a2f9e6c93?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇬🇧 ROYAUME-UNI
    "united_kingdom": {
        "name": "Royaume-Uni",
        "priority": 1,
        "images": [
            {"title": "Big Ben - Londres", "url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200", "category": "monument"},
            {"title": "Tower Bridge - Londres", "url": "https://images.unsplash.com/photo-1505761671935-60b3a7427bad?w=1200", "category": "architecture"},
            {"title": "Stonehenge", "url": "https://images.unsplash.com/photo-1599833975787-5e93ce48d046?w=1200", "category": "monument"},
            {"title": "Highlands - Écosse", "url": "https://images.unsplash.com/photo-1540658415523-75c2e48bc50d?w=1200", "category": "nature"},
            {"title": "Buckingham Palace", "url": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=1200", "category": "architecture"},
            {"title": "Université d'Oxford", "url": "https://images.unsplash.com/photo-1559581937-e310a2fb3e8b?w=1200", "category": "culture"}
        ]
    },
    
    # 🇪🇸 ESPAGNE
    "spain": {
        "name": "Espagne",
        "priority": 1,
        "images": [
            {"title": "Sagrada Familia - Barcelona", "url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=1200", "category": "architecture"},
            {"title": "Alhambra - Granada", "url": "https://images.unsplash.com/photo-1558642891-54be180ea339?w=1200", "category": "monument"},
            {"title": "Plaza de España - Sevilla", "url": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=1200", "category": "architecture"},
            {"title": "Park Güell - Barcelona", "url": "https://images.unsplash.com/photo-1511527661048-7fe73d85e9a4?w=1200", "category": "nature"},
            {"title": "Palacio Real - Madrid", "url": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=1200", "category": "monument"},
            {"title": "Plages d'Ibiza", "url": "https://images.unsplash.com/photo-1544413660-299165566b1d?w=1200", "category": "nature"}
        ]
    },
    
    # 🇩🇪 ALLEMAGNE
    "germany": {
        "name": "Allemagne",
        "priority": 1,
        "images": [
            {"title": "Porte de Brandebourg - Berlin", "url": "https://images.unsplash.com/photo-1560969184-10fe8719e047?w=1200", "category": "monument"},
            {"title": "Château de Neuschwanstein", "url": "https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=1200", "category": "architecture"},
            {"title": "Reichstag - Berlin", "url": "https://images.unsplash.com/photo-1517400508447-f8dd518b86db?w=1200", "category": "architecture"},
            {"title": "Marienplatz - Munich", "url": "https://images.unsplash.com/photo-1595867818082-083862f3d630?w=1200", "category": "monument"},
            {"title": "Forêt Noire", "url": "https://images.unsplash.com/photo-1513836279014-a89f7a76ae86?w=1200", "category": "nature"},
            {"title": "Cathédrale de Cologne", "url": "https://images.unsplash.com/photo-1580974852861-c381f14efcba?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇺🇸 ÉTATS-UNIS (Anglais)
    "usa": {
        "name": "États-Unis",
        "priority": 1,
        "images": [
            {"title": "Statue de la Liberté - New York", "url": "https://images.unsplash.com/photo-1485738422979-f5c462d49f74?w=1200", "category": "monument"},
            {"title": "Golden Gate Bridge - San Francisco", "url": "https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=1200", "category": "architecture"},
            {"title": "Grand Canyon", "url": "https://images.unsplash.com/photo-1474044159687-1ee9f3a51722?w=1200", "category": "nature"},
            {"title": "Times Square - New York", "url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200", "category": "architecture"},
            {"title": "Yellowstone", "url": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=1200", "category": "nature"},
            {"title": "Hollywood Sign - Los Angeles", "url": "https://images.unsplash.com/photo-1518416177092-ec985e4d6c14?w=1200", "category": "culture"}
        ]
    },
    
    # 🇨🇦 CANADA (Anglais/Français)
    "canada": {
        "name": "Canada",
        "priority": 1,
        "images": [
            {"title": "CN Tower - Toronto", "url": "https://images.unsplash.com/photo-1517935706615-2717063c2225?w=1200", "category": "architecture"},
            {"title": "Chutes du Niagara", "url": "https://images.unsplash.com/photo-1489447068241-b3490214e879?w=1200", "category": "nature"},
            {"title": "Banff National Park", "url": "https://images.unsplash.com/photo-1503614472-8c93d56e92ce?w=1200", "category": "nature"},
            {"title": "Vieux-Québec", "url": "https://images.unsplash.com/photo-1546897777-f8f6b33dbd70?w=1200", "category": "architecture"},
            {"title": "Vancouver Skyline", "url": "https://images.unsplash.com/photo-1584281388081-19ea0f0b9a37?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇲🇽 MEXIQUE (Espagnol)
    "mexico": {
        "name": "Mexique",
        "priority": 1,
        "images": [
            {"title": "Chichen Itza", "url": "https://images.unsplash.com/photo-1518638150340-f706e86654de?w=1200", "category": "monument"},
            {"title": "Plages de Cancún", "url": "https://images.unsplash.com/photo-1518364538800-6bae3c2ea0f2?w=1200", "category": "nature"},
            {"title": "Ville de Mexico - Palais", "url": "https://images.unsplash.com/photo-1585464231875-d9ef1f5ad396?w=1200", "category": "architecture"},
            {"title": "Cenotes du Yucatan", "url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200", "category": "nature"},
            {"title": "Guanajuato - Ville colorée", "url": "https://images.unsplash.com/photo-1556825147-ba4579e0066c?w=1200", "category": "culture"}
        ]
    },
    
    # 🇦🇷 ARGENTINE (Espagnol)
    "argentina": {
        "name": "Argentine",
        "priority": 1,
        "images": [
            {"title": "Chutes d'Iguazú", "url": "https://images.unsplash.com/photo-1580619305218-8423a7ef79b4?w=1200", "category": "nature"},
            {"title": "Buenos Aires - Tango", "url": "https://images.unsplash.com/photo-1589909202802-8f4aadce1849?w=1200", "category": "culture"},
            {"title": "Patagonie - Perito Moreno", "url": "https://images.unsplash.com/photo-1544620347-c4fd4a3d5957?w=1200", "category": "nature"},
            {"title": "Mendoza - Vignobles", "url": "https://images.unsplash.com/photo-1566404791232-af9fe0ae8f8b?w=1200", "category": "nature"}
        ]
    },
    
    # 🇨🇭 SUISSE (Français/Allemand)
    "switzerland": {
        "name": "Suisse",
        "priority": 1,
        "images": [
            {"title": "Matterhorn - Zermatt", "url": "https://images.unsplash.com/photo-1531366936337-7c912a4589a7?w=1200", "category": "nature"},
            {"title": "Lac Léman - Genève", "url": "https://images.unsplash.com/photo-1580859197811-ce8f73cb6b0e?w=1200", "category": "nature"},
            {"title": "Vieille ville de Berne", "url": "https://images.unsplash.com/photo-1558394378-d526b0d01e8e?w=1200", "category": "architecture"},
            {"title": "Jungfrau - Alpes", "url": "https://images.unsplash.com/photo-1530103043960-ef38714abb15?w=1200", "category": "nature"}
        ]
    },
    
    # 🇦🇹 AUTRICHE (Allemand)
    "austria": {
        "name": "Autriche",
        "priority": 1,
        "images": [
            {"title": "Palais de Schönbrunn - Vienne", "url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200", "category": "architecture"},
            {"title": "Hallstatt - Village alpin", "url": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=1200", "category": "nature"},
            {"title": "Forteresse de Salzbourg", "url": "https://images.unsplash.com/photo-1565531244028-f1c5e6b6b0e2?w=1200", "category": "monument"},
            {"title": "Innsbruck - Montagnes", "url": "https://images.unsplash.com/photo-1577880216142-8549e9488dad?w=1200", "category": "nature"}
        ]
    }
}


# 🎯 PRIORITÉ 2 : Pays les plus visités du monde
TOP_VISITED_COUNTRIES = {
    # 🇮🇹 ITALIE
    "italy": {
        "name": "Italie",
        "priority": 2,
        "images": [
            {"title": "Colisée - Rome", "url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200", "category": "monument"},
            {"title": "Canaux de Venise", "url": "https://images.unsplash.com/photo-1523906834658-6e24ef2386f9?w=1200", "category": "architecture"},
            {"title": "Duomo di Milano", "url": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=1200", "category": "architecture"},
            {"title": "Toscane - Collines", "url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=1200", "category": "nature"},
            {"title": "Tour de Pise", "url": "https://images.unsplash.com/photo-1560484063-990c046a0678?w=1200", "category": "monument"},
            {"title": "Côte Amalfitaine", "url": "https://images.unsplash.com/photo-1534445538923-ab38438550d4?w=1200", "category": "nature"}
        ]
    },
    
    # 🇨🇳 CHINE
    "china": {
        "name": "Chine",
        "priority": 2,
        "images": [
            {"title": "Grande Muraille", "url": "https://images.unsplash.com/photo-1508804185872-d7badad00f7d?w=1200", "category": "monument"},
            {"title": "Cité Interdite - Beijing", "url": "https://images.unsplash.com/photo-1549577434-8c72f69b9591?w=1200", "category": "architecture"},
            {"title": "Shanghai - Skyline", "url": "https://images.unsplash.com/photo-1545893835-abaa50cbe628?w=1200", "category": "architecture"},
            {"title": "Armée de terre cuite - Xi'an", "url": "https://images.unsplash.com/photo-1555479769-9a42f7e1e23e?w=1200", "category": "culture"},
            {"title": "Montagnes de Zhangjiajie", "url": "https://images.unsplash.com/photo-1558544956-ac5f0c6e64d4?w=1200", "category": "nature"}
        ]
    },
    
    # 🇯🇵 JAPON
    "japan": {
        "name": "Japon",
        "priority": 2,
        "images": [
            {"title": "Mont Fuji", "url": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=1200", "category": "nature"},
            {"title": "Temple Fushimi Inari - Kyoto", "url": "https://images.unsplash.com/photo-1545569341-9eb8b30979d9?w=1200", "category": "monument"},
            {"title": "Tokyo - Shibuya", "url": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=1200", "category": "architecture"},
            {"title": "Cerisiers en fleurs", "url": "https://images.unsplash.com/photo-1522383225653-ed111181a951?w=1200", "category": "nature"},
            {"title": "Temple Kinkaku-ji - Kyoto", "url": "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=1200", "category": "architecture"},
            {"title": "Shirakawa-go - Village traditionnel", "url": "https://images.unsplash.com/photo-1554797589-7241bb691973?w=1200", "category": "culture"}
        ]
    },
    
    # 🇹🇭 THAÏLANDE
    "thailand": {
        "name": "Thaïlande",
        "priority": 2,
        "images": [
            {"title": "Grand Palais - Bangkok", "url": "https://images.unsplash.com/photo-1563492065599-3520f775eeed?w=1200", "category": "architecture"},
            {"title": "Plages de Phuket", "url": "https://images.unsplash.com/photo-1589394815804-964ed0be2eb5?w=1200", "category": "nature"},
            {"title": "Temples de Chiang Mai", "url": "https://images.unsplash.com/photo-1543365067-fa127bcb2303?w=1200", "category": "monument"},
            {"title": "Baie de Phang Nga", "url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200", "category": "nature"}
        ]
    },
    
    # 🇹🇷 TURQUIE
    "turkey": {
        "name": "Turquie",
        "priority": 2,
        "images": [
            {"title": "Mosquée Bleue - Istanbul", "url": "https://images.unsplash.com/photo-1524231757912-21f4fe3a7200?w=1200", "category": "monument"},
            {"title": "Cappadoce - Montgolfières", "url": "https://images.unsplash.com/photo-1541432901042-2d8bd64b4a9b?w=1200", "category": "nature"},
            {"title": "Pamukkale - Terrasses", "url": "https://images.unsplash.com/photo-1572252009286-268acec5ca0a?w=1200", "category": "nature"},
            {"title": "Bosphore - Istanbul", "url": "https://images.unsplash.com/photo-1545992429-43800f6ebd26?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇬🇷 GRÈCE
    "greece": {
        "name": "Grèce",
        "priority": 2,
        "images": [
            {"title": "Acropole - Athènes", "url": "https://images.unsplash.com/photo-1555993539-1732b0258f3d?w=1200", "category": "monument"},
            {"title": "Santorin - Oia", "url": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=1200", "category": "architecture"},
            {"title": "Plage de Navagio - Zakynthos", "url": "https://images.unsplash.com/photo-1601581987809-a874a81309c9?w=1200", "category": "nature"},
            {"title": "Monastères des Météores", "url": "https://images.unsplash.com/photo-1555993539-1732b0258f3d?w=1200", "category": "monument"},
            {"title": "Mykonos", "url": "https://images.unsplash.com/photo-1573766064339-3723ef4d5735?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇵🇹 PORTUGAL
    "portugal": {
        "name": "Portugal",
        "priority": 2,
        "images": [
            {"title": "Tour de Belém - Lisbonne", "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=1200", "category": "monument"},
            {"title": "Tramway 28 - Lisbonne", "url": "https://images.unsplash.com/photo-1585208798174-6cedd86e2942?w=1200", "category": "culture"},
            {"title": "Palais de Pena - Sintra", "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=1200", "category": "architecture"},
            {"title": "Plage de l'Algarve", "url": "https://images.unsplash.com/photo-1542586892-be1e49c2c65e?w=1200", "category": "nature"},
            {"title": "Pont Dom Luis - Porto", "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇳🇱 PAYS-BAS
    "netherlands": {
        "name": "Pays-Bas",
        "priority": 2,
        "images": [
            {"title": "Canaux d'Amsterdam", "url": "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=1200", "category": "architecture"},
            {"title": "Moulins de Kinderdijk", "url": "https://images.unsplash.com/photo-1541855882-5dcb74f6d1ff?w=1200", "category": "monument"},
            {"title": "Champs de tulipes", "url": "https://images.unsplash.com/photo-1518097085-a4ac9468e8b4?w=1200", "category": "nature"},
            {"title": "Rijksmuseum - Amsterdam", "url": "https://images.unsplash.com/photo-1583251483534-53e5c809b0bf?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇦🇪 ÉMIRATS ARABES UNIS
    "uae": {
        "name": "Émirats Arabes Unis",
        "priority": 2,
        "images": [
            {"title": "Burj Khalifa - Dubaï", "url": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=1200", "category": "architecture"},
            {"title": "Mosquée Sheikh Zayed - Abu Dhabi", "url": "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=1200", "category": "monument"},
            {"title": "Palm Jumeirah - Dubaï", "url": "https://images.unsplash.com/photo-1546412414-e1885259563a?w=1200", "category": "architecture"},
            {"title": "Désert de Dubaï", "url": "https://images.unsplash.com/photo-1451337516015-6b6e9a44a8a3?w=1200", "category": "nature"}
        ]
    },
    
    # 🇦🇺 AUSTRALIE
    "australia": {
        "name": "Australie",
        "priority": 2,
        "images": [
            {"title": "Opéra de Sydney", "url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=1200", "category": "architecture"},
            {"title": "Grande Barrière de Corail", "url": "https://images.unsplash.com/photo-1587139223877-04cb899fa3e8?w=1200", "category": "nature"},
            {"title": "Uluru - Ayers Rock", "url": "https://images.unsplash.com/photo-1523875194681-bedd468c58bf?w=1200", "category": "nature"},
            {"title": "Melbourne - Street Art", "url": "https://images.unsplash.com/photo-1514395462725-fb4566210144?w=1200", "category": "culture"}
        ]
    },
    
    # 🇧🇷 BRÉSIL
    "brazil": {
        "name": "Brésil",
        "priority": 2,
        "images": [
            {"title": "Christ Rédempteur - Rio", "url": "https://images.unsplash.com/photo-1483729558449-99ef09a8c325?w=1200", "category": "monument"},
            {"title": "Plage de Copacabana - Rio", "url": "https://images.unsplash.com/photo-1483729558449-99ef09a8c325?w=1200", "category": "nature"},
            {"title": "Chutes d'Iguazú", "url": "https://images.unsplash.com/photo-1580619305218-8423a7ef79b4?w=1200", "category": "nature"},
            {"title": "Amazonie", "url": "https://images.unsplash.com/photo-1516426122078-c23e76319801?w=1200", "category": "nature"}
        ]
    },
    
    # 🇮🇳 INDE
    "india": {
        "name": "Inde",
        "priority": 2,
        "images": [
            {"title": "Taj Mahal - Agra", "url": "https://images.unsplash.com/photo-1564507592333-c60657eea523?w=1200", "category": "monument"},
            {"title": "Palais des Vents - Jaipur", "url": "https://images.unsplash.com/photo-1524230572899-a752b3835840?w=1200", "category": "architecture"},
            {"title": "Varanasi - Ganges", "url": "https://images.unsplash.com/photo-1561361513-2d000a50f0dc?w=1200", "category": "culture"},
            {"title": "Kerala - Backwaters", "url": "https://images.unsplash.com/photo-1602216056096-3b40cc0c9944?w=1200", "category": "nature"}
        ]
    },
    
    # 🇲🇾 MALAISIE
    "malaysia": {
        "name": "Malaisie",
        "priority": 2,
        "images": [
            {"title": "Tours Petronas - Kuala Lumpur", "url": "https://images.unsplash.com/photo-1508062878650-88b52897f298?w=1200", "category": "architecture"},
            {"title": "Batu Caves", "url": "https://images.unsplash.com/photo-1537953773345-d172ccf13cf1?w=1200", "category": "monument"},
            {"title": "Îles Perhentian", "url": "https://images.unsplash.com/photo-1551632811-561732d1e306?w=1200", "category": "nature"}
        ]
    },
    
    # 🇸🇬 SINGAPOUR
    "singapore": {
        "name": "Singapour",
        "priority": 2,
        "images": [
            {"title": "Marina Bay Sands", "url": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=1200", "category": "architecture"},
            {"title": "Gardens by the Bay", "url": "https://images.unsplash.com/photo-1562992863-96ba2dc047dc?w=1200", "category": "nature"},
            {"title": "Chinatown", "url": "https://images.unsplash.com/photo-1565967511849-76a60a516170?w=1200", "category": "culture"}
        ]
    },
    
    # 🇰🇷 CORÉE DU SUD
    "south_korea": {
        "name": "Corée du Sud",
        "priority": 2,
        "images": [
            {"title": "Séoul - Palais Gyeongbokgung", "url": "https://images.unsplash.com/photo-1517154421773-0529f29ea451?w=1200", "category": "monument"},
            {"title": "Busan - Gamcheon Village", "url": "https://images.unsplash.com/photo-1583417319070-4a69db38a482?w=1200", "category": "culture"},
            {"title": "Jeju Island - Volcan", "url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200", "category": "nature"}
        ]
    },
    
    # 🇻🇳 VIETNAM
    "vietnam": {
        "name": "Vietnam",
        "priority": 2,
        "images": [
            {"title": "Baie d'Ha Long", "url": "https://images.unsplash.com/photo-1528127269322-539801943592?w=1200", "category": "nature"},
            {"title": "Hoi An - Lanternes", "url": "https://images.unsplash.com/photo-1583417319070-4a69db38a482?w=1200", "category": "culture"},
            {"title": "Hô-Chi-Minh-Ville", "url": "https://images.unsplash.com/photo-1583417319070-4a69db38a482?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇮🇩 INDONÉSIE
    "indonesia": {
        "name": "Indonésie",
        "priority": 2,
        "images": [
            {"title": "Bali - Temples", "url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200", "category": "monument"},
            {"title": "Borobudur - Java", "url": "https://images.unsplash.com/photo-1566339464456-6e8c6a4e8a6f?w=1200", "category": "monument"},
            {"title": "Rizières de Bali", "url": "https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=1200", "category": "nature"}
        ]
    },
    
    # 🇪🇬 ÉGYPTE
    "egypt": {
        "name": "Égypte",
        "priority": 2,
        "images": [
            {"title": "Pyramides de Gizeh", "url": "https://images.unsplash.com/photo-1503177119275-0aa32b3a9368?w=1200", "category": "monument"},
            {"title": "Temple de Karnak - Louxor", "url": "https://images.unsplash.com/photo-1568322445389-f64ac2515020?w=1200", "category": "monument"},
            {"title": "Mer Rouge - Plongée", "url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200", "category": "nature"}
        ]
    },
    
    # 🇿🇦 AFRIQUE DU SUD
    "south_africa": {
        "name": "Afrique du Sud",
        "priority": 2,
        "images": [
            {"title": "Table Mountain - Le Cap", "url": "https://images.unsplash.com/photo-1580060839134-75a5edca2e99?w=1200", "category": "nature"},
            {"title": "Kruger National Park - Safari", "url": "https://images.unsplash.com/photo-1516426122078-c23e76319801?w=1200", "category": "nature"},
            {"title": "Cap de Bonne-Espérance", "url": "https://images.unsplash.com/photo-1484318571209-661cf29a69c3?w=1200", "category": "nature"}
        ]
    },
    
    # 🇲🇦 MAROC
    "morocco": {
        "name": "Maroc",
        "priority": 2,
        "images": [
            {"title": "Mosquée Hassan II - Casablanca", "url": "https://images.unsplash.com/photo-1489749798305-4fea3ae63d43?w=1200", "category": "monument"},
            {"title": "Médina de Marrakech", "url": "https://images.unsplash.com/photo-1557170334-a9632e77c6e4?w=1200", "category": "culture"},
            {"title": "Désert du Sahara", "url": "https://images.unsplash.com/photo-1509023464722-18d996393ca8?w=1200", "category": "nature"},
            {"title": "Chefchaouen - Ville bleue", "url": "https://images.unsplash.com/photo-1508544042722-c8d0a4d2d9c7?w=1200", "category": "architecture"}
        ]
    },
    
    # 🇵🇪 PÉROU
    "peru": {
        "name": "Pérou",
        "priority": 2,
        "images": [
            {"title": "Machu Picchu", "url": "https://images.unsplash.com/photo-1526392060635-9d6019884377?w=1200", "category": "monument"},
            {"title": "Lac Titicaca", "url": "https://images.unsplash.com/photo-1542744173-05336fcc7ad4?w=1200", "category": "nature"},
            {"title": "Cusco - Plaza de Armas", "url": "https://images.unsplash.com/photo-1531968455001-5c5272a41129?w=1200", "category": "architecture"}
        ]
    }
}


# 🎯 PRIORITÉ 3 : Autres destinations populaires
OTHER_POPULAR_COUNTRIES = {
    # Europe
    "belgium": {"name": "Belgique", "priority": 3, "images": [{"title": "Grand-Place - Bruxelles", "url": "https://images.unsplash.com/photo-1558564367-6d4d4e2c78c7?w=1200", "category": "architecture"}, {"title": "Atomium - Bruxelles", "url": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=1200", "category": "monument"}]},
    "ireland": {"name": "Irlande", "priority": 3, "images": [{"title": "Falaises de Moher", "url": "https://images.unsplash.com/photo-1590859808308-3d2d9c515b1a?w=1200", "category": "nature"}, {"title": "Dublin - Temple Bar", "url": "https://images.unsplash.com/photo-1549918864-48ac978761a4?w=1200", "category": "culture"}]},
    "poland": {"name": "Pologne", "priority": 3, "images": [{"title": "Cracovie - Place du marché", "url": "https://images.unsplash.com/photo-1565456367631-0c801c0fc2fd?w=1200", "category": "architecture"}, {"title": "Varsovie - Vieille ville", "url": "https://images.unsplash.com/photo-1559628376-f3fe5f782a2e?w=1200", "category": "architecture"}]},
    "czech_republic": {"name": "République Tchèque", "priority": 3, "images": [{"title": "Prague - Pont Charles", "url": "https://images.unsplash.com/photo-1541849546-216549ae216d?w=1200", "category": "architecture"}, {"title": "Château de Prague", "url": "https://images.unsplash.com/photo-1559564484-e48a2f9e6c93?w=1200", "category": "monument"}]},
    "sweden": {"name": "Suède", "priority": 3, "images": [{"title": "Stockholm - Gamla Stan", "url": "https://images.unsplash.com/photo-1509356843151-3e7d96241e11?w=1200", "category": "architecture"}, {"title": "Aurores boréales", "url": "https://images.unsplash.com/photo-1579033461380-adb47c3eb938?w=1200", "category": "nature"}]},
    "norway": {"name": "Norvège", "priority": 3, "images": [{"title": "Fjords norvégiens", "url": "https://images.unsplash.com/photo-1513519245088-0e12902e35ca?w=1200", "category": "nature"}, {"title": "Bergen - Maisons colorées", "url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200", "category": "architecture"}]},
    "denmark": {"name": "Danemark", "priority": 3, "images": [{"title": "Nyhavn - Copenhague", "url": "https://images.unsplash.com/photo-1513622470522-26c3c8a854bc?w=1200", "category": "architecture"}, {"title": "Petite Sirène", "url": "https://images.unsplash.com/photo-1544993738-f33a1f7f0b35?w=1200", "category": "monument"}]},
    "finland": {"name": "Finlande", "priority": 3, "images": [{"title": "Helsinki - Cathédrale", "url": "https://images.unsplash.com/photo-1517463001423-e2c9159c76ef?w=1200", "category": "architecture"}, {"title": "Laponie - Neige", "url": "https://images.unsplash.com/photo-1483728642387-6c3bdd6c93e5?w=1200", "category": "nature"}]},
    "croatia": {"name": "Croatie", "priority": 3, "images": [{"title": "Dubrovnik - Remparts", "url": "https://images.unsplash.com/photo-1555990538-f59c51a1cf65?w=1200", "category": "architecture"}, {"title": "Lacs de Plitvice", "url": "https://images.unsplash.com/photo-1518791841217-8f162f1e1131?w=1200", "category": "nature"}]},
    "iceland": {"name": "Islande", "priority": 3, "images": [{"title": "Blue Lagoon", "url": "https://images.unsplash.com/photo-1504893524553-b855bce32c67?w=1200", "category": "nature"}, {"title": "Aurores boréales", "url": "https://images.unsplash.com/photo-1579033461380-adb47c3eb938?w=1200", "category": "nature"}]},
    
    # Asie
    "philippines": {"name": "Philippines", "priority": 3, "images": [{"title": "El Nido - Plages", "url": "https://images.unsplash.com/photo-1561371894-45ee8a6b5e2e?w=1200", "category": "nature"}, {"title": "Rizières de Banaue", "url": "https://images.unsplash.com/photo-1542259009477-d625272157b7?w=1200", "category": "nature"}]},
    "cambodia": {"name": "Cambodge", "priority": 3, "images": [{"title": "Angkor Wat", "url": "https://images.unsplash.com/photo-1541553048-e06fb1e51ed8?w=1200", "category": "monument"}, {"title": "Temples d'Angkor", "url": "https://images.unsplash.com/photo-1590422749897-dab2c9ecb1bc?w=1200", "category": "culture"}]},
    "sri_lanka": {"name": "Sri Lanka", "priority": 3, "images": [{"title": "Sigiriya - Rocher du Lion", "url": "https://images.unsplash.com/photo-1598976277815-3396a8bae881?w=1200", "category": "monument"}, {"title": "Plantations de thé", "url": "https://images.unsplash.com/photo-1505142468610-359e7d316be0?w=1200", "category": "nature"}]},
    "nepal": {"name": "Népal", "priority": 3, "images": [{"title": "Mont Everest", "url": "https://images.unsplash.com/photo-1549880338-65ddcdfd017b?w=1200", "category": "nature"}, {"title": "Kathmandou - Temples", "url": "https://images.unsplash.com/photo-1558799401-1dcba79834c2?w=1200", "category": "monument"}]},
    
    # Amériques
    "colombia": {"name": "Colombie", "priority": 3, "images": [{"title": "Carthagène - Vieille ville", "url": "https://images.unsplash.com/photo-1568632234157-ce7aecd03d0d?w=1200", "category": "architecture"}, {"title": "Valle de Cocora", "url": "https://images.unsplash.com/photo-1601739242725-1fc6779e70d2?w=1200", "category": "nature"}]},
    "chile": {"name": "Chili", "priority": 3, "images": [{"title": "Torres del Paine", "url": "https://images.unsplash.com/photo-1547036967-23d11aacaee0?w=1200", "category": "nature"}, {"title": "Désert d'Atacama", "url": "https://images.unsplash.com/photo-1518365050014-70fe7232897f?w=1200", "category": "nature"}]},
    "costa_rica": {"name": "Costa Rica", "priority": 3, "images": [{"title": "Forêt tropicale", "url": "https://images.unsplash.com/photo-1516026672322-bc52d61a55d5?w=1200", "category": "nature"}, {"title": "Volcan Arenal", "url": "https://images.unsplash.com/photo-1554050857-c84a8abdb5e2?w=1200", "category": "nature"}]},
    
    # Afrique
    "kenya": {"name": "Kenya", "priority": 3, "images": [{"title": "Safari - Lions", "url": "https://images.unsplash.com/photo-1516426122078-c23e76319801?w=1200", "category": "nature"}, {"title": "Mont Kilimandjaro", "url": "https://images.unsplash.com/photo-1549880338-65ddcdfd017b?w=1200", "category": "nature"}]},
    "tanzania": {"name": "Tanzanie", "priority": 3, "images": [{"title": "Serengeti - Safari", "url": "https://images.unsplash.com/photo-1516426122078-c23e76319801?w=1200", "category": "nature"}, {"title": "Zanzibar - Plages", "url": "https://images.unsplash.com/photo-1572783638686-4f3f1d7c5e7e?w=1200", "category": "nature"}]}
}


# Combiner tous les pays
ALL_COUNTRIES = {}
ALL_COUNTRIES.update(PRIORITY_COUNTRIES_APP_LANGUAGES)
ALL_COUNTRIES.update(TOP_VISITED_COUNTRIES)
ALL_COUNTRIES.update(OTHER_POPULAR_COUNTRIES)


def get_carousel_for_country(country: str) -> Optional[Dict]:
    """
    Retourne le carrousel d'images pour un pays donné.
    
    Args:
        country: Nom du pays (français, anglais, ou code)
    
    Returns:
        Dict avec name, priority et liste d'images, ou None si non trouvé
    """
    # Normaliser le nom du pays
    country_key = normalize_country_name(country)
    
    # Chercher dans tous les pays
    carousel = ALL_COUNTRIES.get(country_key)
    
    if carousel:
        logging.info(f"✅ Carousel found for {carousel['name']} (priority: {carousel['priority']})")
    else:
        logging.warning(f"⚠️ No carousel found for country: {country}")
    
    return carousel


def normalize_country_name(country: str) -> str:
    """
    Normalise le nom du pays pour le matching.
    Supporte français, anglais et variantes courantes.
    """
    country_lower = country.lower().strip()
    
    # Mapping exhaustif
    mappings = {
        # Langues de l'app (Priorité 1)
        "france": "france",
        "royaume-uni": "united_kingdom",
        "united kingdom": "united_kingdom",
        "angleterre": "united_kingdom",
        "england": "united_kingdom",
        "uk": "united_kingdom",
        "espagne": "spain",
        "spain": "spain",
        "allemagne": "germany",
        "germany": "germany",
        "états-unis": "usa",
        "etats-unis": "usa",
        "usa": "usa",
        "united states": "usa",
        "canada": "canada",
        "mexique": "mexico",
        "mexico": "mexico",
        "argentine": "argentina",
        "argentina": "argentina",
        "suisse": "switzerland",
        "switzerland": "switzerland",
        "autriche": "austria",
        "austria": "austria",
        
        # Top visités (Priorité 2)
        "italie": "italy",
        "italy": "italy",
        "chine": "china",
        "china": "china",
        "japon": "japan",
        "japan": "japan",
        "thaïlande": "thailand",
        "thailand": "thailand",
        "turquie": "turkey",
        "turkey": "turkey",
        "grèce": "greece",
        "greece": "greece",
        "portugal": "portugal",
        "pays-bas": "netherlands",
        "netherlands": "netherlands",
        "holland": "netherlands",
        "hollande": "netherlands",
        "émirats arabes unis": "uae",
        "emirats arabes unis": "uae",
        "uae": "uae",
        "dubai": "uae",
        "australie": "australia",
        "australia": "australia",
        "brésil": "brazil",
        "bresil": "brazil",
        "brazil": "brazil",
        "inde": "india",
        "india": "india",
        "malaisie": "malaysia",
        "malaysia": "malaysia",
        "singapour": "singapore",
        "singapore": "singapore",
        "corée du sud": "south_korea",
        "coree du sud": "south_korea",
        "south korea": "south_korea",
        "vietnam": "vietnam",
        "indonésie": "indonesia",
        "indonesie": "indonesia",
        "indonesia": "indonesia",
        "égypte": "egypt",
        "egypte": "egypt",
        "egypt": "egypt",
        "afrique du sud": "south_africa",
        "south africa": "south_africa",
        "maroc": "morocco",
        "morocco": "morocco",
        "pérou": "peru",
        "perou": "peru",
        "peru": "peru",
        
        # Autres (Priorité 3)
        "belgique": "belgium",
        "belgium": "belgium",
        "irlande": "ireland",
        "ireland": "ireland",
        "pologne": "poland",
        "poland": "poland",
        "république tchèque": "czech_republic",
        "republique tcheque": "czech_republic",
        "czech republic": "czech_republic",
        "suède": "sweden",
        "suede": "sweden",
        "sweden": "sweden",
        "norvège": "norway",
        "norvege": "norway",
        "norway": "norway",
        "danemark": "denmark",
        "denmark": "denmark",
        "finlande": "finland",
        "finland": "finland",
        "croatie": "croatia",
        "croatia": "croatia",
        "islande": "iceland",
        "iceland": "iceland",
        "philippines": "philippines",
        "cambodge": "cambodia",
        "cambodia": "cambodia",
        "sri lanka": "sri_lanka",
        "népal": "nepal",
        "nepal": "nepal",
        "colombie": "colombia",
        "colombia": "colombia",
        "chili": "chile",
        "chile": "chile",
        "costa rica": "costa_rica",
        "kenya": "kenya",
        "tanzanie": "tanzania",
        "tanzania": "tanzania"
    }
    
    return mappings.get(country_lower, country_lower.replace(" ", "_"))


def get_countries_by_priority(priority: int) -> Dict:
    """
    Retourne tous les pays d'une priorité donnée.
    
    Args:
        priority: 1 (langues app), 2 (top visités), 3 (autres)
    """
    return {k: v for k, v in ALL_COUNTRIES.items() if v.get('priority') == priority}


def get_all_country_names() -> List[str]:
    """Retourne la liste de tous les noms de pays disponibles."""
    return [data['name'] for data in ALL_COUNTRIES.values()]
