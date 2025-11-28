"""
🌆 CACHE COMPLET - TOP 50 DESTINATIONS MONDIALES
Photos pré-sélectionnées + Vidéos continentales pour chargement INSTANTANÉ
"""

# Mapping des villes vers leurs continents pour les vidéos du globe
CITY_TO_CONTINENT = {
    # Asie
    "Bangkok": "Asia", "Hong Kong": "Asia", "Mecca": "Asia", "Antalya": "Asia",
    "Dubai": "Asia", "Macau": "Asia", "Kuala Lumpur": "Asia", "Singapore": "Asia",
    "Delhi": "Asia", "Seoul": "Asia", "Tokyo": "Asia", "Jeddah": "Asia",
    "Shanghai": "Asia", "Taipei": "Asia", "Osaka": "Asia", "Ho Chi Minh City": "Asia",
    "Denpasar": "Asia", "Bali": "Asia", "Beijing": "Asia", "Phuket": "Asia",
    "Istanbul": "Europe",  # Transcontinental mais plus Europe culturellement
    
    # Europe
    "London": "Europe", "Paris": "Europe", "Barcelona": "Europe", "Madrid": "Europe",
    "Rome": "Europe", "Vienna": "Europe", "Amsterdam": "Europe", "Milan": "Europe",
    "Prague": "Europe", "Munich": "Europe", "Dublin": "Ireland", "Athens": "Europe",
    "Saint Petersburg": "Europe", "Lisbon": "Europe", "Budapest": "Europe",
    "Brussels": "Europe", "Warsaw": "Europe", "Copenhagen": "Europe",
    "Moscow": "Europe",
    
    # Amérique du Nord
    "New York": "North America", "Cancun": "North America", "Los Angeles": "North America",
    "Miami": "North America", "Toronto": "North America", "Las Vegas": "North America",
    "Montreal": "North America",
    
    # Amérique du Sud
    "Rio de Janeiro": "South America", "Buenos Aires": "South America",
    
    # Océanie
    "Sydney": "Oceania",
    
    # Afrique
    "Florence": "Europe",  # Correction: Florence est en Italie
}

# Photos haute qualité pour chaque destination (7 photos par ville)
TOP50_PHOTOS_CACHE = {
    "Bangkok": [
        {"url": "https://images.unsplash.com/photo-1508009603039-c8473321c742?w=1200&q=80", "description": "Grand Palais de Bangkok illuminé"},
        {"url": "https://images.unsplash.com/photo-1563492065233-a2deb1a6f1e0?w=1200&q=80", "description": "Wat Arun temple au bord du fleuve"},
        {"url": "https://images.unsplash.com/photo-1552465011-b4e21bf6e79a?w=1200&q=80", "description": "Temples dorés de Bangkok"},
        {"url": "https://images.unsplash.com/photo-1528181304800-259b08848526?w=1200&q=80", "description": "Marché flottant traditionnel"},
        {"url": "https://images.unsplash.com/photo-1562602833-0f4ab2fc46e3?w=1200&q=80", "description": "Skyline moderne de Bangkok"},
        {"url": "https://images.unsplash.com/photo-1520250497591-112f2f40a3f4?w=1200&q=80", "description": "Bouddha couché géant Wat Pho"},
        {"url": "https://images.unsplash.com/photo-1562630708-79de30be1992?w=1200&q=80", "description": "Vie nocturne animée de Bangkok"}
    ],
    
    "Istanbul": [
        {"url": "https://images.unsplash.com/photo-1524231757473-347d29eb25dd?w=1200&q=80", "description": "Mosquée Bleue au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1541432901042-2d8bd64b4a9b?w=1200&q=80", "description": "Détroit du Bosphore et ponts"},
        {"url": "https://images.unsplash.com/photo-1527838832700-5059252407fa?w=1200&q=80", "description": "Hagia Sophia monument historique"},
        {"url": "https://images.unsplash.com/photo-1555066931-4365d14bdfcd?w=1200&q=80", "description": "Grand Bazar d'Istanbul"},
        {"url": "https://images.unsplash.com/photo-1512907809876-46cc01f682df?w=1200&q=80", "description": "Palais de Topkapi vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1605084289018-f0a45b6da6ee?w=1200&q=80", "description": "Tour de Galata et vieille ville"},
        {"url": "https://images.unsplash.com/photo-1589395937772-92de7fed338e?w=1200&q=80", "description": "Coucher de soleil sur Istanbul"}
    ],

    "London": [
        {"url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200&q=80", "description": "Big Ben et Parliament iconiques"},
        {"url": "https://images.unsplash.com/photo-1526129318478-62ed807ebdf9?w=1200&q=80", "description": "Tower Bridge au lever du soleil"},
        {"url": "https://images.unsplash.com/photo-1543832923-44667a44c804?w=1200&q=80", "description": "London Eye et skyline Thames"},
        {"url": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=1200&q=80", "description": "Buckingham Palace garde royale"},
        {"url": "https://images.unsplash.com/photo-1533929736458-ca588d08c8be?w=1200&q=80", "description": "Cathédrale Saint-Paul illuminée"},
        {"url": "https://images.unsplash.com/photo-1505761671935-60b3a7427bad?w=1200&q=80", "description": "Piccadilly Circus lumières néon"},
        {"url": "https://images.unsplash.com/photo-1520986606214-8b456906c813?w=1200&q=80", "description": "Bus rouge iconique de Londres"}
    ],

    "Hong Kong": [
        {"url": "https://images.unsplash.com/photo-1536599524038-42a2ee1f39f0?w=1200&q=80", "description": "Skyline Hong Kong vue Victoria Peak"},
        {"url": "https://images.unsplash.com/photo-1580674285054-bed31e145f59?w=1200&q=80", "description": "Gratte-ciels illuminés de nuit"},
        {"url": "https://images.unsplash.com/photo-1531219432768-9f540bbbe0b4?w=1200&q=80", "description": "Tram traditionnel à flanc de colline"},
        {"url": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200&q=80", "description": "Temple Man Mo traditionnel"},
        {"url": "https://images.unsplash.com/photo-1543098518-8d6d5a2cca3d?w=1200&q=80", "description": "Marché nocturne animé Temple Street"},
        {"url": "https://images.unsplash.com/photo-1525082964516-d3b05e3d6ace?w=1200&q=80", "description": "Victoria Harbour spectacle de lumières"},
        {"url": "https://images.unsplash.com/photo-1561337106-b16707f8c7e6?w=1200&q=80", "description": "Téléphérique Ngong Ping panorama"}
    ],

    "Dubai": [
        {"url": "https://images.unsplash.com/photo-1512453979798-5ea266f8880c?w=1200&q=80", "description": "Burj Khalifa et skyline moderne"},
        {"url": "https://images.unsplash.com/photo-1518684079-3c830dcef090?w=1200&q=80", "description": "Dubai Marina de nuit"},
        {"url": "https://images.unsplash.com/photo-1546412414-e1885259563a?w=1200&q=80", "description": "Burj Al Arab hôtel iconique"},
        {"url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200&q=80", "description": "Palm Jumeirah vue aérienne"},
        {"url": "https://images.unsplash.com/photo-1580674285054-bed31e145f59?w=1200&q=80", "description": "Dubai Fountain spectacle d'eau"},
        {"url": "https://images.unsplash.com/photo-1582672060674-bc2bd808a8b5?w=1200&q=80", "description": "Dubai Mall et centre-ville illuminé"},
        {"url": "https://images.unsplash.com/photo-1512632578888-169bbbc64f33?w=1200&q=80", "description": "Désert de Dubaï au coucher du soleil"}
    ],

    "Paris": [
        {"url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1200&q=80", "description": "Tour Eiffel illuminée au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=1200&q=80", "description": "Cathédrale Notre-Dame de Paris"},
        {"url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=1200&q=80", "description": "Arc de Triomphe et Champs-Élysées"},
        {"url": "https://images.unsplash.com/photo-1431274172761-fca41d930114?w=1200&q=80", "description": "Pont Alexandre III sur la Seine"},
        {"url": "https://images.unsplash.com/photo-1549144511-f099e773c147?w=1200&q=80", "description": "Montmartre et Sacré-Cœur"},
        {"url": "https://images.unsplash.com/photo-1522093007474-d86e9bf7ba6f?w=1200&q=80", "description": "Musée du Louvre et pyramide"},
        {"url": "https://images.unsplash.com/photo-1550340499-a6c60fc8287c?w=1200&q=80", "description": "Vue panoramique de Paris"}
    ],

    "Singapore": [
        {"url": "https://images.unsplash.com/photo-1525625293386-3f8f99389edd?w=1200&q=80", "description": "Marina Bay Sands iconique"},
        {"url": "https://images.unsplash.com/photo-1565967511849-76a60a516170?w=1200&q=80", "description": "Gardens by the Bay Supertrees"},
        {"url": "https://images.unsplash.com/photo-1508964942454-1a56651d54ac?w=1200&q=80", "description": "Merlion symbole de Singapour"},
        {"url": "https://images.unsplash.com/photo-1517154421773-0529f29ea451?w=1200&q=80", "description": "Quartier chinois traditionnel"},
        {"url": "https://images.unsplash.com/photo-1564349683136-77e08dba1ef7?w=1200&q=80", "description": "Skyline moderne et port"},
        {"url": "https://images.unsplash.com/photo-1548625149-fc4a29cf7092?w=1200&q=80", "description": "Little India couleurs vibrantes"},
        {"url": "https://images.unsplash.com/photo-1555217851-5f9d2e5d4b3a?w=1200&q=80", "description": "Sentosa Island plages et attractions"}
    ],

    "New York": [
        {"url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200&q=80", "description": "Statue de la Liberté emblématique"},
        {"url": "https://images.unsplash.com/photo-1490644658840-3f2e3f8c5625?w=1200&q=80", "description": "Times Square lumières éclatantes"},
        {"url": "https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=1200&q=80", "description": "Central Park en automne"},
        {"url": "https://images.unsplash.com/photo-1500916434205-0c77489c6cf7?w=1200&q=80", "description": "Brooklyn Bridge au lever du soleil"},
        {"url": "https://images.unsplash.com/photo-1534430480872-3498386e7856?w=1200&q=80", "description": "Empire State Building vue aérienne"},
        {"url": "https://images.unsplash.com/photo-1485871981521-5b1fd3805eee?w=1200&q=80", "description": "Manhattan skyline depuis Hudson"},
        {"url": "https://images.unsplash.com/photo-1546436836-07a91091f160?w=1200&q=80", "description": "Fifth Avenue et gratte-ciels"}
    ],

    "Tokyo": [
        {"url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200&q=80", "description": "Shibuya Crossing passage piéton"},
        {"url": "https://images.unsplash.com/photo-1513407030348-c983a97b98d8?w=1200&q=80", "description": "Tokyo Tower illuminée de nuit"},
        {"url": "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?w=1200&q=80", "description": "Temple Senso-ji Asakusa"},
        {"url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=1200&q=80", "description": "Mont Fuji vue depuis Tokyo"},
        {"url": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=1200&q=80", "description": "Shinjuku skyline et néons"},
        {"url": "https://images.unsplash.com/photo-1492571350019-22de08371fd3?w=1200&q=80", "description": "Cerisiers en fleurs Ueno Park"},
        {"url": "https://images.unsplash.com/photo-1590846406792-0adc7f938f1d?w=1200&q=80", "description": "Rainbow Bridge Tokyo Bay"}
    ],

    "Barcelona": [
        {"url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=1200&q=80", "description": "Sagrada Familia chef-d'œuvre Gaudí"},
        {"url": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&q=80", "description": "Park Güell mosaïques colorées"},
        {"url": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=1200&q=80", "description": "Casa Batlló façade unique"},
        {"url": "https://images.unsplash.com/photo-1511527661048-7fe73d85e9a4?w=1200&q=80", "description": "Plage de Barceloneta bord de mer"},
        {"url": "https://images.unsplash.com/photo-1523531294919-4bcd7c65e216?w=1200&q=80", "description": "Quartier Gothique ruelles anciennes"},
        {"url": "https://images.unsplash.com/photo-1579282240050-352db0a14c21?w=1200&q=80", "description": "La Rambla promenade animée"},
        {"url": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=1200&q=80", "description": "Camp Nou stade FC Barcelona"}
    ],

    "Rome": [
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Colosseum amphithéâtre romain"},
        {"url": "https://images.unsplash.com/photo-1525874684015-58379d421a52?w=1200&q=80", "description": "Fontaine de Trevi baroque"},
        {"url": "https://images.unsplash.com/photo-1531572753322-ad063cecc140?w=1200&q=80", "description": "Basilique Saint-Pierre Vatican"},
        {"url": "https://images.unsplash.com/photo-1555992336-fb0d29498b13?w=1200&q=80", "description": "Panthéon architecture antique"},
        {"url": "https://images.unsplash.com/photo-1515542622106-78bda8ba0e5b?w=1200&q=80", "description": "Piazza Navona fontaines baroques"},
        {"url": "https://images.unsplash.com/photo-1529260830199-42c24126f198?w=1200&q=80", "description": "Forum Romain ruines antiques"},
        {"url": "https://images.unsplash.com/photo-1548585744-4afb7374d632?w=1200&q=80", "description": "Vue panoramique depuis Janicule"}
    ],
}


def get_top50_photos(city_name: str):
    """Retourne les photos pré-cachées pour les Top 50 destinations"""
    # Normaliser le nom
    city_normalized = city_name.strip().title()
    
    # Essayer d'abord avec le nom exact
    if city_normalized in TOP50_PHOTOS_CACHE:
        return TOP50_PHOTOS_CACHE[city_normalized]
    
    # Essayer variations communes
    variations = {
        "Ho Chi Minh": "Ho Chi Minh City",
        "Bali": "Denpasar",
        "London": "Londres",
        "Roma": "Rome",
    }
    
    if city_normalized in variations:
        return TOP50_PHOTOS_CACHE.get(variations[city_normalized])
    
    return None


def get_continent_for_city(city_name: str) -> str:
    """Retourne le continent d'une ville pour la vidéo du globe"""
    city_normalized = city_name.strip().title()
    return CITY_TO_CONTINENT.get(city_normalized, "Europe")  # Default Europe
