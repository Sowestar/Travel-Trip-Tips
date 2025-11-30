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
    "Montreal": "North America", "Cancún": "North America",
    
    # Amérique du Sud
    "Rio de Janeiro": "South America", "Buenos Aires": "South America",
    
    # Océanie
    "Sydney": "Oceania",
    
    # Afrique
    "Cairo": "Africa", "Le Caire": "Africa",
    "Marrakech": "Africa", "Marrakesh": "Africa",
    "Florence": "Europe",
    "Vienna": "Europe",
    "Milan": "Europe",
    "Munich": "Europe",
    "Delhi": "Asia",
    "Copenhagen": "Europe",
    "Budapest": "Europe",
    "Kuala Lumpur": "Asia",
    "Osaka": "Asia",
    "Ho Chi Minh City": "Asia",
    "Denpasar": "Asia",
    "Bali": "Asia",
    "Saint Petersburg": "Europe",
    "Dublin": "Europe",
    "Warsaw": "Europe",
    "Phuket": "Asia",
    "Beijing": "Asia",
    "Taipei": "Asia"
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

    "Los Angeles": [
        {"url": "https://images.unsplash.com/photo-1533174072545-7a4b6ad7a6c3?w=1200&q=80", "description": "Hollywood Sign collines iconiques"},
        {"url": "https://images.unsplash.com/photo-1534190239940-9ba8944ea261?w=1200&q=80", "description": "Santa Monica Pier et plage"},
        {"url": "https://images.unsplash.com/photo-1518416177092-ec985d04e51c?w=1200&q=80", "description": "Griffith Observatory vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1515542622106-78bda8ba0e5b?w=1200&q=80", "description": "Venice Beach promenade colorée"},
        {"url": "https://images.unsplash.com/photo-1542259009477-d625272157b7?w=1200&q=80", "description": "Downtown LA skyline moderne"},
        {"url": "https://images.unsplash.com/photo-1580655653885-65763b2597d0?w=1200&q=80", "description": "Beverly Hills palmeraies luxueuses"},
        {"url": "https://images.unsplash.com/photo-1543716091-a840c05249ec?w=1200&q=80", "description": "Coucher de soleil Malibu Beach"}
    ],

    "Moscow": [
        {"url": "https://images.unsplash.com/photo-1513326738677-b964603b136d?w=1200&q=80", "description": "Place Rouge et Kremlin illuminés"},
        {"url": "https://images.unsplash.com/photo-1523509433743-6f42a58221df?w=1200&q=80", "description": "Cathédrale Saint-Basile couleurs"},
        {"url": "https://images.unsplash.com/photo-1547448415-e9f5b28e570d?w=1200&q=80", "description": "Métro de Moscou architecture"},
        {"url": "https://images.unsplash.com/photo-1520106212299-d99c443e4568?w=1200&q=80", "description": "Rivière Moskova et gratte-ciels"},
        {"url": "https://images.unsplash.com/photo-1512495039889-523f3c2e9c75?w=1200&q=80", "description": "Théâtre Bolchoï façade classique"},
        {"url": "https://images.unsplash.com/photo-1548445072-4db87af4bd64?w=1200&q=80", "description": "Jardin Alexandre et tours Kremlin"},
        {"url": "https://images.unsplash.com/photo-1572120360610-d971b9d7767c?w=1200&q=80", "description": "Moscow City gratte-ciels modernes"}
    ],

    "Madrid": [
        {"url": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=1200&q=80", "description": "Plaza Mayor architecture baroque"},
        {"url": "https://images.unsplash.com/photo-1543783207-ec64e4d95325?w=1200&q=80", "description": "Palais Royal de Madrid"},
        {"url": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=1200&q=80", "description": "Parc du Retiro lac et monuments"},
        {"url": "https://images.unsplash.com/photo-1512207736890-6ffed8a84e8d?w=1200&q=80", "description": "Gran Vía avenue animée"},
        {"url": "https://images.unsplash.com/photo-1547981609-4b6bfe67ca0b?w=1200&q=80", "description": "Puerta del Sol emblématique"},
        {"url": "https://images.unsplash.com/photo-1570213489059-0aac6626cade?w=1200&q=80", "description": "Temple de Debod coucher de soleil"},
        {"url": "https://images.unsplash.com/photo-1562887189-0c20e8a829a0?w=1200&q=80", "description": "Musée du Prado art classique"}
    ],

    "Seoul": [
        {"url": "https://images.unsplash.com/photo-1517154421773-0529f29ea451?w=1200&q=80", "description": "Gyeongbokgung Palace traditionnel"},
        {"url": "https://images.unsplash.com/photo-1558862107-d49ef8a8d6e3?w=1200&q=80", "description": "Quartier Gangnam skyline moderne"},
        {"url": "https://images.unsplash.com/photo-1528738726570-bfab13ba5b69?w=1200&q=80", "description": "Bukchon Hanok Village maisons"},
        {"url": "https://images.unsplash.com/photo-1517154421773-0529f29ea451?w=1200&q=80", "description": "N Seoul Tower illuminée nuit"},
        {"url": "https://images.unsplash.com/photo-1524661135-423995f22d0b?w=1200&q=80", "description": "Myeongdong shopping animé"},
        {"url": "https://images.unsplash.com/photo-1540959733332-eab4deabeeaf?w=1200&q=80", "description": "Rivière Han et ponts illuminés"},
        {"url": "https://images.unsplash.com/photo-1553913861-c0fddf2619ee?w=1200&q=80", "description": "Hongdae quartier jeune et coloré"}
    ],

    "Shanghai": [
        {"url": "https://images.unsplash.com/photo-1512753360435-329c4535a9a7?w=1200&q=80", "description": "Bund promenade et gratte-ciels"},
        {"url": "https://images.unsplash.com/photo-1548411715-e68f5b3d2c32?w=1200&q=80", "description": "Oriental Pearl Tower emblématique"},
        {"url": "https://images.unsplash.com/photo-1545893835-abaa50cbe628?w=1200&q=80", "description": "Pudong skyline futuriste nuit"},
        {"url": "https://images.unsplash.com/photo-1537881557538-1d9a77c4b58b?w=1200&q=80", "description": "Yu Garden jardin traditionnel"},
        {"url": "https://images.unsplash.com/photo-1559592413-7cec4d0cae2b?w=1200&q=80", "description": "Nanjing Road shopping néons"},
        {"url": "https://images.unsplash.com/photo-1551976669-37e4e71e8a35?w=1200&q=80", "description": "French Concession architecture"},
        {"url": "https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=1200&q=80", "description": "Temple du Bouddha de Jade"}
    ],

    "Sydney": [
        {"url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=1200&q=80", "description": "Sydney Opera House iconique"},
        {"url": "https://images.unsplash.com/photo-1524293368346-5d4b4cd0f7b5?w=1200&q=80", "description": "Harbour Bridge coucher de soleil"},
        {"url": "https://images.unsplash.com/photo-1528072164453-f4e8ef0d475a?w=1200&q=80", "description": "Bondi Beach plage célèbre"},
        {"url": "https://images.unsplash.com/photo-1549180030-48bf079fb38a?w=1200&q=80", "description": "Circular Quay port animé"},
        {"url": "https://images.unsplash.com/photo-1523482580672-f109ba8cb9be?w=1200&q=80", "description": "Darling Harbour waterfront moderne"},
        {"url": "https://images.unsplash.com/photo-1533709752211-118fcaf03312?w=1200&q=80", "description": "Royal Botanic Gardens verdoyants"},
        {"url": "https://images.unsplash.com/photo-1514395462725-fb4566210144?w=1200&q=80", "description": "The Rocks quartier historique"}
    ],

    "Cairo": [
        {"url": "https://images.unsplash.com/photo-1576904758219-499e790abe6c?w=1200&q=80", "description": "Sphinx et pyramides vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1692986172150-ec32dccfa5f0?w=1200&q=80", "description": "Grande pyramide ciel bleu"},
        {"url": "https://images.unsplash.com/photo-1757240758722-52aa9986f5da?w=1200&q=80", "description": "Sphinx gros plan ciel bleu"},
        {"url": "https://images.unsplash.com/photo-1647534721348-beebf6a2fa52?w=1200&q=80", "description": "Sphinx et pyramides avec touristes"},
        {"url": "https://images.unsplash.com/photo-1668647027251-2ad6c4166e13?w=1200&q=80", "description": "Sphinx éclairage dramatique"},
        {"url": "https://images.unsplash.com/photo-1667852976103-54718f19d453?w=1200&q=80", "description": "Pyramides noir et blanc artistique"},
        {"url": "https://images.unsplash.com/photo-1597534397241-ab0ede0878df?w=1200&q=80", "description": "Pyramides avec échelle humaine"}
    ],

    "Le Caire": [
        {"url": "https://images.unsplash.com/photo-1576904758219-499e790abe6c?w=1200&q=80", "description": "Sphinx et pyramides vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1692986172150-ec32dccfa5f0?w=1200&q=80", "description": "Grande pyramide ciel bleu"},
        {"url": "https://images.unsplash.com/photo-1757240758722-52aa9986f5da?w=1200&q=80", "description": "Sphinx gros plan ciel bleu"},
        {"url": "https://images.unsplash.com/photo-1647534721348-beebf6a2fa52?w=1200&q=80", "description": "Sphinx et pyramides avec touristes"},
        {"url": "https://images.unsplash.com/photo-1668647027251-2ad6c4166e13?w=1200&q=80", "description": "Sphinx éclairage dramatique"},
        {"url": "https://images.unsplash.com/photo-1667852976103-54718f19d453?w=1200&q=80", "description": "Pyramides noir et blanc artistique"},
        {"url": "https://images.unsplash.com/photo-1597534397241-ab0ede0878df?w=1200&q=80", "description": "Pyramides avec échelle humaine"}
    ],

    "Marrakech": [
        {"url": "https://images.unsplash.com/photo-1653323792487-6ecc6217040b?w=1200&q=80", "description": "Mosquée Koutoubia avec calèche"},
        {"url": "https://images.unsplash.com/photo-1697028654192-7fc892ab2a09?w=1200&q=80", "description": "Riad traditionnel avec piscine"},
        {"url": "https://images.unsplash.com/photo-1628790891462-12fbbe47d08a?w=1200&q=80", "description": "Architecture marocaine traditionnelle"},
        {"url": "https://images.unsplash.com/photo-1716146743408-474521ee8039?w=1200&q=80", "description": "Mosquée Koutoubia vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1661987284979-23568e5f0023?w=1200&q=80", "description": "Mosquée Koutoubia coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1647440869389-eeff9881e258?w=1200&q=80", "description": "Mosquée Koutoubia détaillée"},
        {"url": "https://images.pexels.com/photos/13794444/pexels-photo-13794444.jpeg?w=1200&q=80", "description": "Jardin Majorelle bleu"}
    ],

    "Marrakesh": [
        {"url": "https://images.unsplash.com/photo-1653323792487-6ecc6217040b?w=1200&q=80", "description": "Mosquée Koutoubia avec calèche"},
        {"url": "https://images.unsplash.com/photo-1697028654192-7fc892ab2a09?w=1200&q=80", "description": "Riad traditionnel avec piscine"},
        {"url": "https://images.unsplash.com/photo-1628790891462-12fbbe47d08a?w=1200&q=80", "description": "Architecture marocaine traditionnelle"},
        {"url": "https://images.unsplash.com/photo-1716146743408-474521ee8039?w=1200&q=80", "description": "Mosquée Koutoubia vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1661987284979-23568e5f0023?w=1200&q=80", "description": "Mosquée Koutoubia coucher du soleil"},
        {"url": "https://images.unsplash.com/photo-1647440869389-eeff9881e258?w=1200&q=80", "description": "Mosquée Koutoubia détaillée"},
        {"url": "https://images.pexels.com/photos/13794444/pexels-photo-13794444.jpeg?w=1200&q=80", "description": "Jardin Majorelle bleu"}
    ],

    "Vienna": [
        {"url": "https://images.unsplash.com/photo-1513519245088-0e12902e35ca?w=1200&q=80", "description": "Palais de Schönbrunn baroque"},
        {"url": "https://images.unsplash.com/photo-1551552424-6b6e9d8fcdf1?w=1200&q=80", "description": "Cathédrale Saint-Étienne gothique"},
        {"url": "https://images.unsplash.com/photo-1609856878074-cf31e21ccb6b?w=1200&q=80", "description": "Hofburg palais impérial"},
        {"url": "https://images.unsplash.com/photo-1516550893923-42d28e5677af?w=1200&q=80", "description": "Opéra d'État de Vienne"},
        {"url": "https://images.unsplash.com/photo-1498503182468-3b51cbb6cb24?w=1200&q=80", "description": "Ringstrasse boulevards élégants"},
        {"url": "https://images.unsplash.com/photo-1555340629-dddf6b52f50a?w=1200&q=80", "description": "Café viennois traditionnel"},
        {"url": "https://images.unsplash.com/photo-1564088782544-c683e91e5b1a?w=1200&q=80", "description": "Prater grande roue historique"}
    ],

    "Amsterdam": [
        {"url": "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=1200&q=80", "description": "Canaux d'Amsterdam maisons typiques"},
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Vélos le long des canaux"},
        {"url": "https://images.unsplash.com/photo-1512470876302-972faa2aa9a4?w=1200&q=80", "description": "Quartier Jordaan pittoresque"},
        {"url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=1200&q=80", "description": "Rijksmuseum et I Amsterdam"},
        {"url": "https://images.unsplash.com/photo-1584003420788-d3a0c27e8399?w=1200&q=80", "description": "Tulipes au Keukenhof printemps"},
        {"url": "https://images.unsplash.com/photo-1559564484-e48fc6e0cf64?w=1200&q=80", "description": "Maison Anne Frank historique"},
        {"url": "https://images.unsplash.com/photo-1500533421028-35da4c852af7?w=1200&q=80", "description": "Marché aux fleurs coloré"}
    ],

    "Lisbon": [
        {"url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=1200&q=80", "description": "Tramway jaune 28 collines"},
        {"url": "https://images.unsplash.com/photo-1526893381316-ad804e0cd37e?w=1200&q=80", "description": "Tour de Belém bord du Tage"},
        {"url": "https://images.unsplash.com/photo-1548707309-dcebeab9ea9b?w=1200&q=80", "description": "Alfama quartier ancien azulejos"},
        {"url": "https://images.unsplash.com/photo-1562840673-45af1316f586?w=1200&q=80", "description": "Pont 25 Avril suspendu rouge"},
        {"url": "https://images.unsplash.com/photo-1543737177-4b2d495d6f2d?w=1200&q=80", "description": "Praça do Comércio place majestueuse"},
        {"url": "https://images.unsplash.com/photo-1588688283106-d22dccb51f84?w=1200&q=80", "description": "Monastère des Hiéronymites"},
        {"url": "https://images.unsplash.com/photo-1585208798174-6cedd86e019a?w=1200&q=80", "description": "Miradouro panorama ville orange"}
    ],

    "Prague": [
        {"url": "https://images.unsplash.com/photo-1541849546-216549ae216b?w=1200&q=80", "description": "Pont Charles et tours médiévales"},
        {"url": "https://images.unsplash.com/photo-1519677100203-a0e668c92439?w=1200&q=80", "description": "Vieille ville horloge astronomique"},
        {"url": "https://images.unsplash.com/photo-1541364983171-a8ba01e95cfc?w=1200&q=80", "description": "Château de Prague vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Cathédrale Saint-Guy gothique"},
        {"url": "https://images.unsplash.com/photo-1596414086775-3e321ab08f36?w=1200&q=80", "description": "Petřín tour observation colline"},
        {"url": "https://images.unsplash.com/photo-1555895998-f6bf8e987fa8?w=1200&q=80", "description": "Ruelle Dorée maisons colorées"},
        {"url": "https://images.unsplash.com/photo-1581885835861-e7e2e6133f3e?w=1200&q=80", "description": "Vltava rivière coucher de soleil"}
    ],

    "Miami": [
        {"url": "https://images.unsplash.com/photo-1533106418989-88406c7cc8ca?w=1200&q=80", "description": "South Beach art déco coloré"},
        {"url": "https://images.unsplash.com/photo-1514214246283-d427a95c5d2f?w=1200&q=80", "description": "Ocean Drive palmiers néons"},
        {"url": "https://images.unsplash.com/photo-1501509497947-782640655d5f?w=1200&q=80", "description": "Wynwood Walls street art"},
        {"url": "https://images.unsplash.com/photo-1545154803-cd0a6c14e01f?w=1200&q=80", "description": "Bayside Marketplace port plaisance"},
        {"url": "https://images.unsplash.com/photo-1506059612708-99d6c258160e?w=1200&q=80", "description": "Downtown Miami skyline nocturne"},
        {"url": "https://images.unsplash.com/photo-1526129318478-62ed807ebdf9?w=1200&q=80", "description": "Key Biscayne plages turquoise"},
        {"url": "https://images.unsplash.com/photo-1503220317375-aaad61436b1b?w=1200&q=80", "description": "Little Havana culture cubaine"}
    ],

    "Athens": [
        {"url": "https://images.unsplash.com/photo-1555993539-1732b0258235?w=1200&q=80", "description": "Acropole Parthénon antique"},
        {"url": "https://images.unsplash.com/photo-1603565816030-6b389eeb23cb?w=1200&q=80", "description": "Temple de Zeus Olympien colonnes"},
        {"url": "https://images.unsplash.com/photo-1601581987809-a874a81309c9?w=1200&q=80", "description": "Plaka quartier ancien ruelles"},
        {"url": "https://images.unsplash.com/photo-1585783132926-4f1d2a1d7710?w=1200&q=80", "description": "Stade panathénaïque marbre blanc"},
        {"url": "https://images.unsplash.com/photo-1582407947304-fd86f028f716?w=1200&q=80", "description": "Monastiraki marché aux puces"},
        {"url": "https://images.unsplash.com/photo-1612357564666-3fdc9e3ebd33?w=1200&q=80", "description": "Mont Lycabette vue panoramique"},
        {"url": "https://images.unsplash.com/photo-1530841377377-3ff06c0ca713?w=1200&q=80", "description": "Place Syntagma parlement"}
    ],

    "Las Vegas": [
        {"url": "https://images.unsplash.com/photo-1465408390460-aedd36d1e3c4?w=1200&q=80", "description": "Las Vegas Strip néons nocturnes"},
        {"url": "https://images.unsplash.com/photo-1515012978554-ed94c306b24d?w=1200&q=80", "description": "Bellagio fontaines spectaculaires"},
        {"url": "https://images.unsplash.com/photo-1582719188393-bb71ca45dbb9?w=1200&q=80", "description": "Fremont Street lumières LED"},
        {"url": "https://images.unsplash.com/photo-1550019058-b53e8e32c251?w=1200&q=80", "description": "Luxor pyramide faisceau lumière"},
        {"url": "https://images.unsplash.com/photo-1470214203101-78e0b41da9cf?w=1200&q=80", "description": "High Roller grande roue géante"},
        {"url": "https://images.unsplash.com/photo-1538151625511-341be457e3ca?w=1200&q=80", "description": "Red Rock Canyon désert nature"},
        {"url": "https://images.unsplash.com/photo-1488188840666-e2308741a62f?w=1200&q=80", "description": "Caesars Palace architecture romaine"}
    ],

    "Buenos Aires": [
        {"url": "https://images.unsplash.com/photo-1589909202802-8f4aadce1849?w=1200&q=80", "description": "La Boca Caminito maisons colorées"},
        {"url": "https://images.unsplash.com/photo-1612543691827-85beb3c5f02b?w=1200&q=80", "description": "Plaza de Mayo Casa Rosada"},
        {"url": "https://images.unsplash.com/photo-1558381229-c4f4cd9f79b3?w=1200&q=80", "description": "Recoleta cimetière artistique"},
        {"url": "https://images.unsplash.com/photo-1613490493576-7fde63acd811?w=1200&q=80", "description": "Puerto Madero docks modernes"},
        {"url": "https://images.unsplash.com/photo-1606840825031-fa47d32148d8?w=1200&q=80", "description": "San Telmo marché antiquités tango"},
        {"url": "https://images.unsplash.com/photo-1611690267198-c88cf6e18e2a?w=1200&q=80", "description": "Obelisco avenue 9 de Julio"},
        {"url": "https://images.unsplash.com/photo-1562904403-a5106bef8120?w=1200&q=80", "description": "Teatro Colón opéra magnifique"}
    ],

    "Rio De Janeiro": [
        {"url": "https://images.unsplash.com/photo-1483729558449-99ef09a8c325?w=1200&q=80", "description": "Christ Rédempteur Corcovado"},
        {"url": "https://images.unsplash.com/photo-1516306580123-e6e52b1b7b5f?w=1200&q=80", "description": "Pain de Sucre téléphérique vue"},
        {"url": "https://images.unsplash.com/photo-1518639192441-8fce0a366e2e?w=1200&q=80", "description": "Copacabana Beach plage iconique"},
        {"url": "https://images.unsplash.com/photo-1544989164-fb8e974a2fa4?w=1200&q=80", "description": "Ipanema coucher de soleil mer"},
        {"url": "https://images.unsplash.com/photo-1546995807-8c50f0e5e1a1?w=1200&q=80", "description": "Escalier Selarón mosaïques colorées"},
        {"url": "https://images.unsplash.com/photo-1609783658283-bd8a7ab30ccb?w=1200&q=80", "description": "Lapa arches aqueduc historique"},
        {"url": "https://images.unsplash.com/photo-1531969179221-3946e6b5a5e7?w=1200&q=80", "description": "Baie de Guanabara panorama"}
    ],

    "Milan": [
        {"url": "https://images.unsplash.com/photo-1543487945-139481f73d3b?w=1200&q=80", "description": "Duomo de Milan cathédrale gothique"},
        {"url": "https://images.unsplash.com/photo-1568849676085-51415703900f?w=1200&q=80", "description": "Galleria Vittorio Emanuele II arcade"},
        {"url": "https://images.unsplash.com/photo-1596699778577-73153ec43579?w=1200&q=80", "description": "Château Sforza forteresse"},
        {"url": "https://images.unsplash.com/photo-1565008576549-57569a49371d?w=1200&q=80", "description": "La Scala opéra célèbre"},
        {"url": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=1200&q=80", "description": "Navigli canaux pittoresques"},
        {"url": "https://images.unsplash.com/photo-1531846749798-b0c7e5b2ce09?w=1200&q=80", "description": "Brera quartier artistique"},
        {"url": "https://images.unsplash.com/photo-1546274112-ebd2eb43e66a?w=1200&q=80", "description": "Fashion district boutiques luxe"}
    ],

    "Munich": [
        {"url": "https://images.unsplash.com/photo-1595867818082-083862f3d630?w=1200&q=80", "description": "Marienplatz nouvelle mairie gothique"},
        {"url": "https://images.unsplash.com/photo-1563225409-127c18758bd5?w=1200&q=80", "description": "Hofbräuhaus brasserie historique"},
        {"url": "https://images.unsplash.com/photo-1612191796143-c13c6f2db8d6?w=1200&q=80", "description": "Jardin anglais surf rivière"},
        {"url": "https://images.unsplash.com/photo-1611670411340-39c47bb0981e?w=1200&q=80", "description": "Nymphenburg palais baroque"},
        {"url": "https://images.unsplash.com/photo-1556636823-23d5d14a6cd7?w=1200&q=80", "description": "Allianz Arena stade futuriste"},
        {"url": "https://images.unsplash.com/photo-1577986426139-19cb5f6f51f4?w=1200&q=80", "description": "Viktualienmarkt marché animé"},
        {"url": "https://images.unsplash.com/photo-1591623293485-d83bcbb4c062?w=1200&q=80", "description": "Oktoberfest tentes bière tradition"}
    ],

    "Delhi": [
        {"url": "https://images.unsplash.com/photo-1587474260584-136574528ed5?w=1200&q=80", "description": "India Gate monument commémoratif"},
        {"url": "https://images.unsplash.com/photo-1597227772957-85d0288b9bb7?w=1200&q=80", "description": "Lotus Temple architecture moderne"},
        {"url": "https://images.unsplash.com/photo-1580481072645-022f9a6dbf27?w=1200&q=80", "description": "Red Fort forteresse rouge"},
        {"url": "https://images.unsplash.com/photo-1587372419628-4f7fa6d5f0b7?w=1200&q=80", "description": "Jama Masjid grande mosquée"},
        {"url": "https://images.unsplash.com/photo-1534695513-63901ebb49c4?w=1200&q=80", "description": "Qutub Minar tour historique"},
        {"url": "https://images.unsplash.com/photo-1569053315402-ee54c2e4b9e1?w=1200&q=80", "description": "Chandni Chowk marché traditionnel"},
        {"url": "https://images.unsplash.com/photo-1573167243872-43c6433b9d40?w=1200&q=80", "description": "Humayun Tomb jardin moghol"}
    ],

    "Kuala Lumpur": [
        {"url": "https://images.unsplash.com/photo-1596422846543-75c6fc197f07?w=1200&q=80", "description": "Petronas Towers jumelles iconiques"},
        {"url": "https://images.unsplash.com/photo-1508062878650-88b52897f298?w=1200&q=80", "description": "Batu Caves temple hindou escaliers"},
        {"url": "https://images.unsplash.com/photo-1580313870202-12eade0bd4b7?w=1200&q=80", "description": "KL Tower observation panoramique"},
        {"url": "https://images.unsplash.com/photo-1595435934249-5df7ed86e1c0?w=1200&q=80", "description": "Merdeka Square historique"},
        {"url": "https://images.unsplash.com/photo-1560895162-05c2c3c5e2e7?w=1200&q=80", "description": "Chinatown Petaling Street marché"},
        {"url": "https://images.unsplash.com/photo-1591159468367-9434607c3f59?w=1200&q=80", "description": "KLCC Park fontaines modernes"},
        {"url": "https://images.unsplash.com/photo-1559663155-f5c5076365f8?w=1200&q=80", "description": "Jalan Alor food street nocturne"}
    ],

    "Toronto": [
        {"url": "https://images.unsplash.com/photo-1517935706615-2717063c2225?w=1200&q=80", "description": "CN Tower tour emblématique"},
        {"url": "https://images.unsplash.com/photo-1567157419929-3ba95986fb88?w=1200&q=80", "description": "Toronto Skyline depuis lac Ontario"},
        {"url": "https://images.unsplash.com/photo-1559564484-e48fc6e0cf64?w=1200&q=80", "description": "Distillery District briques victoriennes"},
        {"url": "https://images.unsplash.com/photo-1568619596829-3f8771b3154f?w=1200&q=80", "description": "Casa Loma château néo-gothique"},
        {"url": "https://images.unsplash.com/photo-1560840067-ddcaeb7831d2?w=1200&q=80", "description": "St Lawrence Market food hall"},
        {"url": "https://images.unsplash.com/photo-1547581683-dea0fbf5bc80?w=1200&q=80", "description": "Harbourfront waterfront promenade"},
        {"url": "https://images.unsplash.com/photo-1519751138087-5bf79df62d5b?w=1200&q=80", "description": "Graffiti Alley street art coloré"}
    ],

    "Copenhagen": [
        {"url": "https://images.unsplash.com/photo-1513622470522-26c3c8a854bc?w=1200&q=80", "description": "Nyhavn canal maisons colorées"},
        {"url": "https://images.unsplash.com/photo-1549340213-e1b006aca29b?w=1200&q=80", "description": "Petite Sirène statue emblématique"},
        {"url": "https://images.unsplash.com/photo-1565008447742-97f6d5d54c53?w=1200&q=80", "description": "Tivoli Gardens parc attractions"},
        {"url": "https://images.unsplash.com/photo-1590641794748-2b9d7ba0ac1c?w=1200&q=80", "description": "Château Rosenborg Renaissance"},
        {"url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=1200&q=80", "description": "Amalienborg palais royal"},
        {"url": "https://images.unsplash.com/photo-1558862107-d49ef8a8d6e3?w=1200&q=80", "description": "Christiania quartier libre alternatif"},
        {"url": "https://images.unsplash.com/photo-1589519160142-b1dff5543a96?w=1200&q=80", "description": "Strøget rue piétonne shopping"}
    ],

    "Budapest": [
        {"url": "https://images.unsplash.com/photo-1541701494587-cb58502866ab?w=1200&q=80", "description": "Parlement hongrois Danube illuminé"},
        {"url": "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72?w=1200&q=80", "description": "Bastion des Pêcheurs néo-roman"},
        {"url": "https://images.unsplash.com/photo-1554647286-f365d7defc2d?w=1200&q=80", "description": "Pont des Chaînes Széchenyi"},
        {"url": "https://images.unsplash.com/photo-1600696280747-fbe0c3dc3f09?w=1200&q=80", "description": "Bains thermaux Széchenyi art nouveau"},
        {"url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&q=80", "description": "Basilique Saint-Étienne dôme"},
        {"url": "https://images.unsplash.com/photo-1589562853085-891811b6d0e3?w=1200&q=80", "description": "Quartier du Château Buda colline"},
        {"url": "https://images.unsplash.com/photo-1578924414914-8fd83adf5f3c?w=1200&q=80", "description": "Grande Synagogue Dohány plus grande"}
    ],

    "Montreal": [
        {"url": "https://images.unsplash.com/photo-1568213112326-0e2e9f2b9196?w=1200&q=80", "description": "Vieux-Montréal pavés historiques"},
        {"url": "https://images.unsplash.com/photo-1519641471654-76ce0107ad1b?w=1200&q=80", "description": "Basilique Notre-Dame intérieur bleu"},
        {"url": "https://images.unsplash.com/photo-1563656157432-67560011e209?w=1200&q=80", "description": "Mont Royal vue panoramique ville"},
        {"url": "https://images.unsplash.com/photo-1567280677866-c7b8ab0eb1ff?w=1200&q=80", "description": "Marché Jean-Talon fermier local"},
        {"url": "https://images.unsplash.com/photo-1576672843344-ec46e0c55b77?w=1200&q=80", "description": "Oratoire Saint-Joseph dôme"},
        {"url": "https://images.unsplash.com/photo-1550850839-8dc894ed385a?w=1200&q=80", "description": "Quartier Plateau murales colorées"},
        {"url": "https://images.unsplash.com/photo-1519659528534-7fd733a832a0?w=1200&q=80", "description": "Port de Montréal fleuve Saint-Laurent"}
    ],

    "Cancun": [
        {"url": "https://images.unsplash.com/photo-1568402102990-bc541580b59f?w=1200&q=80", "description": "Plages de sable blanc Cancún"},
        {"url": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200&q=80", "description": "Mer turquoise des Caraïbes"},
        {"url": "https://images.unsplash.com/photo-1514282401047-d79a71a590e8?w=1200&q=80", "description": "Chichen Itza pyramide maya"},
        {"url": "https://images.unsplash.com/photo-1558963675-94dc9c4a66a9?w=1200&q=80", "description": "Tulum ruines face à la mer"},
        {"url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=1200&q=80", "description": "Cenote piscine naturelle"},
        {"url": "https://images.unsplash.com/photo-1583037189850-1921ae7c6c22?w=1200&q=80", "description": "Isla Mujeres eaux cristallines"},
        {"url": "https://images.unsplash.com/photo-1565712913161-1bc4b72ad84a?w=1200&q=80", "description": "Zone hôtelière coucher de soleil"}
    ],

    "Osaka": [
        {"url": "https://images.unsplash.com/photo-1590559899731-a382839e5549?w=1200&q=80", "description": "Château d'Osaka majestueux"},
        {"url": "https://images.unsplash.com/photo-1555400082-ac45ebbce8f8?w=1200&q=80", "description": "Dotonbori néons et canaux"},
        {"url": "https://images.unsplash.com/photo-1589452271712-64b8a66c7b71?w=1200&q=80", "description": "Shinsekai tour Tsutenkaku"},
        {"url": "https://images.unsplash.com/photo-1564750497011-ead0ce4b9448?w=1200&q=80", "description": "Umeda Sky Building futuriste"},
        {"url": "https://images.unsplash.com/photo-1589451520117-28ff5b7fa2a3?w=1200&q=80", "description": "Kuromon marché cuisine de rue"},
        {"url": "https://images.unsplash.com/photo-1555041469-a586c61ea9bc?w=1200&q=80", "description": "Sanctuaire Sumiyoshi-taisha traditionnel"},
        {"url": "https://images.unsplash.com/photo-1618053055191-25a3e4f2f13e?w=1200&q=80", "description": "Quartier d'affaires moderne nuit"}
    ],

    "Ho Chi Minh City": [
        {"url": "https://images.unsplash.com/photo-1583417319070-4a69db38a482?w=1200&q=80", "description": "Notre-Dame cathédrale française"},
        {"url": "https://images.unsplash.com/photo-1559592413-7cec4d0cae2b?w=1200&q=80", "description": "Palais de la Réunification historique"},
        {"url": "https://images.unsplash.com/photo-1587793810167-a84920ea0781?w=1200&q=80", "description": "Poste centrale architecture coloniale"},
        {"url": "https://images.unsplash.com/photo-1565069190761-c918acddfa19?w=1200&q=80", "description": "Ben Thanh marché animé"},
        {"url": "https://images.unsplash.com/photo-1557592664-6474d6b50357?w=1200&q=80", "description": "Rue piétonne Nguyen Hue"},
        {"url": "https://images.unsplash.com/photo-1555994876-17709f43c8a5?w=1200&q=80", "description": "Tunnels Cu Chi historiques"},
        {"url": "https://images.unsplash.com/photo-1544986581-efac024faf62?w=1200&q=80", "description": "Skyline moderne Bitexco Tower"}
    ],

    "Denpasar": [
        {"url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&q=80", "description": "Temple Tanah Lot océan"},
        {"url": "https://images.unsplash.com/photo-1555400038-63f5ba517a47?w=1200&q=80", "description": "Rizières en terrasses Tegallalang"},
        {"url": "https://images.unsplash.com/photo-1518548419970-58e3b4079ab2?w=1200&q=80", "description": "Ubud forêt des singes"},
        {"url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200&q=80", "description": "Plages de sable blanc Bali"},
        {"url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&q=80", "description": "Pura Besakih temple sacré"},
        {"url": "https://images.unsplash.com/photo-1580133318324-f2f76d987dd8?w=1200&q=80", "description": "Coucher de soleil Seminyak"},
        {"url": "https://images.unsplash.com/photo-1602002418082-a4443e081dd1?w=1200&q=80", "description": "Mont Batur lever de soleil"}
    ],

    "Florence": [
        {"url": "https://images.unsplash.com/photo-1541960071727-c531398e7494?w=1200&q=80", "description": "Duomo Florence coupole Brunelleschi"},
        {"url": "https://images.unsplash.com/photo-1546438959-6d60fdba3eb1?w=1200&q=80", "description": "Ponte Vecchio pont médiéval"},
        {"url": "https://images.unsplash.com/photo-1515542622106-78bda8ba0e5b?w=1200&q=80", "description": "Piazzale Michelangelo panorama"},
        {"url": "https://images.unsplash.com/photo-1551632809-3143b8e27f73?w=1200&q=80", "description": "Galerie des Offices musée art"},
        {"url": "https://images.unsplash.com/photo-1560707303-4e980ce876ad?w=1200&q=80", "description": "Palazzo Pitti jardins Boboli"},
        {"url": "https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=1200&q=80", "description": "David Michel-Ange Accademia"},
        {"url": "https://images.unsplash.com/photo-1529260830199-42c24126f198?w=1200&q=80", "description": "Basilique Santa Croce fresques"}
    ],

    "Saint Petersburg": [
        {"url": "https://images.unsplash.com/photo-1556610961-2fecc5927173?w=1200&q=80", "description": "Cathédrale Saint-Sauveur sang versé"},
        {"url": "https://images.unsplash.com/photo-1547448415-e9f5b28e570d?w=1200&q=80", "description": "Ermitage musée palais d'Hiver"},
        {"url": "https://images.unsplash.com/photo-1621802575102-df4452c0b77e?w=1200&q=80", "description": "Forteresse Pierre et Paul"},
        {"url": "https://images.unsplash.com/photo-1566469969535-31c97f1c0a8b?w=1200&q=80", "description": "Perspective Nevski avenue principale"},
        {"url": "https://images.unsplash.com/photo-1581695658168-9dba4a6e066f?w=1200&q=80", "description": "Palais de Peterhof fontaines dorées"},
        {"url": "https://images.unsplash.com/photo-1557456170-0cf4f4d0d362?w=1200&q=80", "description": "Nuits blanches ponts levés"},
        {"url": "https://images.unsplash.com/photo-1580674285054-bed31e145f59?w=1200&q=80", "description": "Cathédrale Saint-Isaac colonnes"}
    ],

    "Dublin": [
        {"url": "https://images.unsplash.com/photo-1549918864-48ac978761a4?w=1200&q=80", "description": "Trinity College bibliothèque Long Room"},
        {"url": "https://images.unsplash.com/photo-1551447083-5e7e7305d2e0?w=1200&q=80", "description": "Temple Bar quartier animé pubs"},
        {"url": "https://images.unsplash.com/photo-1561453805-b5d1c1e86f49?w=1200&q=80", "description": "Ha'penny Bridge pont métal"},
        {"url": "https://images.unsplash.com/photo-1590682680588-5c2f8e8e0e7f?w=1200&q=80", "description": "Guinness Storehouse bière irlandaise"},
        {"url": "https://images.unsplash.com/photo-1548707309-dcebeab9ea9b?w=1200&q=80", "description": "Château de Dublin cour royale"},
        {"url": "https://images.unsplash.com/photo-1599809275671-b5942cabc7a2?w=1200&q=80", "description": "St Stephen's Green parc central"},
        {"url": "https://images.unsplash.com/photo-1548585032-10b9f8fb8e70?w=1200&q=80", "description": "Portes géorgiennes colorées"}
    ],

    "Warsaw": [
        {"url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200&q=80", "description": "Vieille ville reconstruite colorée"},
        {"url": "https://images.unsplash.com/photo-1590848162998-3c5c571e8f82?w=1200&q=80", "description": "Château royal place du château"},
        {"url": "https://images.unsplash.com/photo-1558618666-fcd25c85cd64?w=1200&q=80", "description": "Palais de la culture stalinien"},
        {"url": "https://images.unsplash.com/photo-1562594096-b309a82e5c65?w=1200&q=80", "description": "Parc Lazienki palais sur l'eau"},
        {"url": "https://images.unsplash.com/photo-1576089578253-44eb2e02e9c9?w=1200&q=80", "description": "Monument insurrection"},
        {"url": "https://images.unsplash.com/photo-1583416750470-965b2707b355?w=1200&q=80", "description": "Quartier Praga alternatif street art"},
        {"url": "https://images.unsplash.com/photo-1541888946425-d81bb19240f5?w=1200&q=80", "description": "Vistule fleuve promenade"}
    ],

    "Phuket": [
        {"url": "https://images.unsplash.com/photo-1589394815804-964ed0be2eb5?w=1200&q=80", "description": "Patong Beach plage animée"},
        {"url": "https://images.unsplash.com/photo-1558862107-d49ef8a8d6e3?w=1200&q=80", "description": "Big Buddha statue blanche"},
        {"url": "https://images.unsplash.com/photo-1583417319070-4a69db38a482?w=1200&q=80", "description": "Phi Phi Islands eaux turquoise"},
        {"url": "https://images.unsplash.com/photo-1537996194471-e657df975ab4?w=1200&q=80", "description": "Temple Wat Chalong bouddhiste"},
        {"url": "https://images.unsplash.com/photo-1559827260-dc66d52bef19?w=1200&q=80", "description": "Phang Nga Bay rochers calcaires"},
        {"url": "https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=1200&q=80", "description": "Kata Beach coucher de soleil"},
        {"url": "https://images.unsplash.com/photo-1528127269322-539801943592?w=1200&q=80", "description": "Vieux Phuket ville sino-portugaise"}
    ],

    "Beijing": [
        {"url": "https://images.unsplash.com/photo-1508804185872-d7badad00f7d?w=1200&q=80", "description": "Grande Muraille de Chine"},
        {"url": "https://images.unsplash.com/photo-1570521827992-6c4fa2863dcc?w=1200&q=80", "description": "Cité Interdite palais impérial"},
        {"url": "https://images.unsplash.com/photo-1547981609-4b6bfe67ca0b?w=1200&q=80", "description": "Temple du Ciel architecture sacrée"},
        {"url": "https://images.unsplash.com/photo-1559592413-7cec4d0cae2b?w=1200&q=80", "description": "Place Tian'anmen historique"},
        {"url": "https://images.unsplash.com/photo-1598941884824-97a5c2d0c6d9?w=1200&q=80", "description": "Palais d'Été lac Kunming"},
        {"url": "https://images.unsplash.com/photo-1546868871-0a399ce95f0d?w=1200&q=80", "description": "Hutong ruelles traditionnelles"},
        {"url": "https://images.unsplash.com/photo-1587974928442-77dc3e0dba72?w=1200&q=80", "description": "Bird's Nest stade olympique"}
    ],

    "Taipei": [
        {"url": "https://images.unsplash.com/photo-1560419015-7c427e8ae5ba?w=1200&q=80", "description": "Taipei 101 gratte-ciel iconique"},
        {"url": "https://images.unsplash.com/photo-1526666923127-b2970f64b422?w=1200&q=80", "description": "Temple Longshan bouddhiste coloré"},
        {"url": "https://images.unsplash.com/photo-1566062836457-ad5551dd4adf?w=1200&q=80", "description": "Mémorial Chiang Kai-shek"},
        {"url": "https://images.unsplash.com/photo-1590846406792-0adc7f938f1d?w=1200&q=80", "description": "Marché nocturne Shilin street food"},
        {"url": "https://images.unsplash.com/photo-1543717396-96da1e19ae79?w=1200&q=80", "description": "Jiufen village montagne lanternes"},
        {"url": "https://images.unsplash.com/photo-1541592106381-b31e9677c0e5?w=1200&q=80", "description": "Sources chaudes Beitou nature"},
        {"url": "https://images.unsplash.com/photo-1589308078059-be1415eab4c3?w=1200&q=80", "description": "Ximending quartier jeune pop culture"}
    ],
}


def get_top50_photos(city_name: str):
    """Retourne les photos pré-cachées pour les Top 50 destinations"""
    # Nettoyer le nom (enlever pays après virgule)
    city_clean = city_name.split(',')[0].strip().title()
    
    # Essayer d'abord avec le nom nettoyé
    if city_clean in TOP50_PHOTOS_CACHE:
        return TOP50_PHOTOS_CACHE[city_clean]
    
    # Essayer avec le nom complet aussi
    city_full = city_name.strip().title()
    if city_full in TOP50_PHOTOS_CACHE:
        return TOP50_PHOTOS_CACHE[city_full]
    
    # Essayer variations communes
    variations = {
        "Ho Chi Minh": "Ho Chi Minh City",
        "Bali": "Denpasar",
        "London": "Londres",
        "Roma": "Rome",
        "Rio": "Rio De Janeiro",
    }
    
    if city_clean in variations:
        return TOP50_PHOTOS_CACHE.get(variations[city_clean])
    
    return None


def get_continent_for_city(city_name: str) -> str:
    """Retourne le continent d'une ville pour la vidéo du globe"""
    # Nettoyer le nom (enlever pays après virgule)
    city_clean = city_name.split(',')[0].strip().title()
    return CITY_TO_CONTINENT.get(city_clean, "Europe")  # Default Europe
