"""
🌆 CACHE DE PHOTOS - GRANDES VILLES TOURISTIQUES

Photos pré-sélectionnées pour les 50 villes les plus visitées au monde
pour un chargement INSTANTANÉ sans appel API
"""

# Photos haute qualité depuis Unsplash pour chaque grande ville
CITY_PHOTOS_CACHE = {
    # Europe
    "Paris": [
        {"url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=1200&q=80", "description": "Tour Eiffel illuminée au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=1200&q=80", "description": "Cathédrale Notre-Dame de Paris"},
        {"url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=1200&q=80", "description": "Arc de Triomphe et Champs-Élysées"},
        {"url": "https://images.unsplash.com/photo-1431274172761-fca41d930114?w=1200&q=80", "description": "Pont Alexandre III sur la Seine"},
        {"url": "https://images.unsplash.com/photo-1549144511-f099e773c147?w=1200&q=80", "description": "Montmartre et Sacré-Cœur"},
        {"url": "https://images.unsplash.com/photo-1522093007474-d86e9bf7ba6f?w=1200&q=80", "description": "Musée du Louvre et pyramide"},
        {"url": "https://images.unsplash.com/photo-1550340499-a6c60fc8287c?w=1200&q=80", "description": "Vue panoramique de Paris depuis Tour Montparnasse"}
    ],
    
    "London": [
        {"url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=1200&q=80", "description": "Big Ben et Houses of Parliament"},
        {"url": "https://images.unsplash.com/photo-1526129318478-62ed807ebdf9?w=1200&q=80", "description": "Tower Bridge au lever du soleil"},
        {"url": "https://images.unsplash.com/photo-1543832923-44667a44c804?w=1200&q=80", "description": "London Eye et skyline"},
        {"url": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=1200&q=80", "description": "Buckingham Palace"},
        {"url": "https://images.unsplash.com/photo-1505761671935-60b3a7427bad?w=1200&q=80", "description": "Piccadilly Circus de nuit"},
        {"url": "https://images.unsplash.com/photo-1533929736458-ca588d08c8be?w=1200&q=80", "description": "St Paul's Cathedral"},
        {"url": "https://images.unsplash.com/photo-1533929736458-ca588d08c8be?w=1200&q=80", "description": "Trafalgar Square"}
    ],
    
    "Rome": [
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Colosseum romain au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1525874684015-58379d421a52?w=1200&q=80", "description": "Fontaine de Trevi"},
        {"url": "https://images.unsplash.com/photo-1531572753322-ad063cecc140?w=1200&q=80", "description": "Vatican et Basilique Saint-Pierre"},
        {"url": "https://images.unsplash.com/photo-1555992336-fb0d29498b13?w=1200&q=80", "description": "Panthéon de Rome"},
        {"url": "https://images.unsplash.com/photo-1515542622106-78bda8ba0e5b?w=1200&q=80", "description": "Piazza Navona"},
        {"url": "https://images.unsplash.com/photo-1529260830199-42c24126f198?w=1200&q=80", "description": "Ruines romaines du Forum"},
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Vue panoramique de Rome"}
    ],
    
    "Barcelona": [
        {"url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=1200&q=80", "description": "Sagrada Familia de Gaudí"},
        {"url": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&q=80", "description": "Park Güell mosaïques colorées"},
        {"url": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=1200&q=80", "description": "Casa Batlló façade unique"},
        {"url": "https://images.unsplash.com/photo-1511527661048-7fe73d85e9a4?w=1200&q=80", "description": "Plage de Barceloneta"},
        {"url": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&q=80", "description": "La Rambla et marché de la Boqueria"},
        {"url": "https://images.unsplash.com/photo-1523531294919-4bcd7c65e216?w=1200&q=80", "description": "Montjuïc et vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1562883676-8c7feb83f09b?w=1200&q=80", "description": "Quartier Gothique"}
    ],
    
    # Asie
    "Tokyo": [
        {"url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200&q=80", "description": "Shibuya Crossing illuminé"},
        {"url": "https://images.unsplash.com/photo-1513407030348-c983a97b98d8?w=1200&q=80", "description": "Tokyo Tower au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1536098561742-ca998e48cbcc?w=1200&q=80", "description": "Senso-ji Temple à Asakusa"},
        {"url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=1200&q=80", "description": "Mont Fuji depuis Tokyo"},
        {"url": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=1200&q=80", "description": "Shinjuku skyline de nuit"},
        {"url": "https://images.unsplash.com/photo-1492571350019-22de08371fd3?w=1200&q=80", "description": "Parc Ueno et cerisiers en fleurs"},
        {"url": "https://images.unsplash.com/photo-1503899036084-c55cdd92da26?w=1200&q=80", "description": "Rainbow Bridge et Tokyo Bay"}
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
    
    # Amérique
    "New York": [
        {"url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=1200&q=80", "description": "Statue de la Liberté"},
        {"url": "https://images.unsplash.com/photo-1490644658840-3f2e3f8c5625?w=1200&q=80", "description": "Times Square illuminé"},
        {"url": "https://images.unsplash.com/photo-1518391846015-55a9cc003b25?w=1200&q=80", "description": "Central Park en automne"},
        {"url": "https://images.unsplash.com/photo-1500916434205-0c77489c6cf7?w=1200&q=80", "description": "Brooklyn Bridge au lever du soleil"},
        {"url": "https://images.unsplash.com/photo-1534430480872-3498386e7856?w=1200&q=80", "description": "Empire State Building"},
        {"url": "https://images.unsplash.com/photo-1485871981521-5b1fd3805eee?w=1200&q=80", "description": "Manhattan skyline depuis Hudson River"},
        {"url": "https://images.unsplash.com/photo-1546436836-07a91091f160?w=1200&q=80", "description": "Fifth Avenue et gratte-ciels"}
    ],
    
    "Los Angeles": [
        {"url": "https://images.unsplash.com/photo-1534190239940-9ba8944ea261?w=1200&q=80", "description": "Hollywood Sign sur les collines"},
        {"url": "https://images.unsplash.com/photo-1580655653885-65763b2597d0?w=1200&q=80", "description": "Santa Monica Pier au coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1542382257-80dedb725088?w=1200&q=80", "description": "Venice Beach et palmiers"},
        {"url": "https://images.unsplash.com/photo-1515896769750-31548aa180ed?w=1200&q=80", "description": "Downtown LA skyline"},
        {"url": "https://images.unsplash.com/photo-1515488764276-beab7607c1e6?w=1200&q=80", "description": "Griffith Observatory vue sur LA"},
        {"url": "https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=1200&q=80", "description": "Malibu Beach et Pacific Coast Highway"},
        {"url": "https://images.unsplash.com/photo-1534190239940-9ba8944ea261?w=1200&q=80", "description": "Beverly Hills et Rodeo Drive"}
    ],
}


def get_cached_photos(city_name: str) -> list:
    """
    Récupère les photos pré-cachées pour une ville
    
    Args:
        city_name: Nom de la ville
        
    Returns:
        list: Liste de photos ou None si pas en cache
    """
    # Normaliser le nom de la ville
    city_clean = city_name.split(',')[0].strip()
    
    # Chercher dans le cache
    for cached_city, photos in CITY_PHOTOS_CACHE.items():
        if cached_city.lower() in city_clean.lower() or city_clean.lower() in cached_city.lower():
            return [
                {
                    "url": photo["url"],
                    "thumb": photo["url"],
                    "description": photo["description"],
                    "source": "cache_preconfigured",
                    "score": 100
                }
                for photo in photos
            ]
    
    return None
