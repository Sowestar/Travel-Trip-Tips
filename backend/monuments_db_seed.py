"""
🏛️ MONUMENTS DATABASE SEEDER
================================

Crée une base de données MongoDB avec les monuments emblématiques
des top 50 destinations mondiales.

Chaque monument inclut :
- Mots-clés officiels (éviter confusion géographique)
- URLs d'images Cloudinary de haute qualité
- Catégories (architecture, nature, culture, etc.)
- Coordonnées GPS
"""

import os
from pymongo import MongoClient
from dotenv import load_dotenv
from datetime import datetime, timezone

load_dotenv()

# MongoDB connection
MONGO_URL = os.getenv('MONGO_URL', 'mongodb://localhost:27017')
DB_NAME = os.getenv('DB_NAME', 'triptease')

def seed_monuments_db():
    """Peuple la base de données avec les monuments des top 50 destinations"""
    
    client = MongoClient(MONGO_URL)
    db = client[DB_NAME]
    monuments_collection = db['monuments_db']
    
    # Créer les index pour recherche rapide
    monuments_collection.create_index([("city", 1), ("keywords", 1)])
    monuments_collection.create_index([("country", 1)])
    monuments_collection.create_index([("category", 1)])
    
    print("🏛️ Seeding monuments database with top 50 destinations...")
    
    # TOP 50 DESTINATIONS MONDIALES avec monuments emblématiques
    monuments_data = [
        # EUROPE
        {
            "city": "Paris",
            "country": "France",
            "monuments": [
                {
                    "name": "Tour Eiffel",
                    "keywords": ["eiffel tower", "tour eiffel", "iron lady", "champ de mars"],
                    "category": "architecture",
                    "coordinates": {"lat": 48.8584, "lng": 2.2945},
                    "cloudinary_urls": [
                        "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/paris_eiffel_1.jpg",
                        "https://res.cloudinary.com/dtzdckq9h/image/upload/v1/monuments/paris_eiffel_2.jpg"
                    ],
                    "description": "Iconic iron tower, symbol of Paris"
                },
                {
                    "name": "Louvre Museum",
                    "keywords": ["louvre", "musée du louvre", "mona lisa", "pyramid", "pyramide du louvre"],
                    "category": "museum",
                    "coordinates": {"lat": 48.8606, "lng": 2.3376},
                    "cloudinary_urls": [],
                    "description": "World's largest art museum"
                },
                {
                    "name": "Notre-Dame Cathedral",
                    "keywords": ["notre-dame", "notre dame", "cathedral", "cathédrale", "ile de la cite"],
                    "category": "religious",
                    "coordinates": {"lat": 48.8530, "lng": 2.3499},
                    "cloudinary_urls": [],
                    "description": "Gothic cathedral on Île de la Cité"
                },
                {
                    "name": "Arc de Triomphe",
                    "keywords": ["arc de triomphe", "champs elysees", "champs-élysées", "napoleon"],
                    "category": "monument",
                    "coordinates": {"lat": 48.8738, "lng": 2.2950},
                    "cloudinary_urls": [],
                    "description": "Triumphal arch at Champs-Élysées"
                },
                {
                    "name": "Sacré-Cœur",
                    "keywords": ["sacre coeur", "sacré-cœur", "montmartre", "basilica", "basilique"],
                    "category": "religious",
                    "coordinates": {"lat": 48.8867, "lng": 2.3431},
                    "cloudinary_urls": [],
                    "description": "White basilica on Montmartre hill"
                }
            ]
        },
        {
            "city": "London",
            "country": "United Kingdom",
            "monuments": [
                {
                    "name": "Big Ben",
                    "keywords": ["big ben", "elizabeth tower", "clock tower", "westminster", "houses of parliament"],
                    "category": "architecture",
                    "coordinates": {"lat": 51.5007, "lng": -0.1246},
                    "cloudinary_urls": [],
                    "description": "Iconic clock tower at Westminster"
                },
                {
                    "name": "Tower Bridge",
                    "keywords": ["tower bridge", "thames", "bascule bridge", "victorian"],
                    "category": "architecture",
                    "coordinates": {"lat": 51.5055, "lng": -0.0754},
                    "cloudinary_urls": [],
                    "description": "Victorian suspension bridge over Thames"
                },
                {
                    "name": "Buckingham Palace",
                    "keywords": ["buckingham palace", "royal palace", "changing of guard", "queen"],
                    "category": "palace",
                    "coordinates": {"lat": 51.5014, "lng": -0.1419},
                    "cloudinary_urls": [],
                    "description": "Official residence of British monarch"
                },
                {
                    "name": "London Eye",
                    "keywords": ["london eye", "millennium wheel", "ferris wheel", "south bank"],
                    "category": "modern",
                    "coordinates": {"lat": 51.5033, "lng": -0.1196},
                    "cloudinary_urls": [],
                    "description": "Giant observation wheel on Thames"
                }
            ]
        },
        {
            "city": "Rome",
            "country": "Italy",
            "monuments": [
                {
                    "name": "Colosseum",
                    "keywords": ["colosseum", "colosseo", "amphitheatre", "gladiator", "roman", "flavian"],
                    "category": "ancient",
                    "coordinates": {"lat": 41.8902, "lng": 12.4922},
                    "cloudinary_urls": [],
                    "description": "Ancient Roman amphitheatre"
                },
                {
                    "name": "Trevi Fountain",
                    "keywords": ["trevi fountain", "fontana di trevi", "baroque", "coin tradition"],
                    "category": "fountain",
                    "coordinates": {"lat": 41.9009, "lng": 12.4833},
                    "cloudinary_urls": [],
                    "description": "Baroque fountain with coin tradition"
                },
                {
                    "name": "Vatican",
                    "keywords": ["vatican", "st peter", "sistine chapel", "pope", "basilica"],
                    "category": "religious",
                    "coordinates": {"lat": 41.9029, "lng": 12.4534},
                    "cloudinary_urls": [],
                    "description": "Smallest country, home of Pope"
                },
                {
                    "name": "Pantheon",
                    "keywords": ["pantheon", "roman temple", "dome", "rotunda", "ancient rome"],
                    "category": "ancient",
                    "coordinates": {"lat": 41.8986, "lng": 12.4768},
                    "cloudinary_urls": [],
                    "description": "Best-preserved Roman building"
                }
            ]
        },
        {
            "city": "Barcelona",
            "country": "Spain",
            "monuments": [
                {
                    "name": "Sagrada Família",
                    "keywords": ["sagrada familia", "sagrada família", "gaudi", "basilica", "unfinished"],
                    "category": "religious",
                    "coordinates": {"lat": 41.4036, "lng": 2.1744},
                    "cloudinary_urls": [],
                    "description": "Gaudí's unfinished basilica masterpiece"
                },
                {
                    "name": "Park Güell",
                    "keywords": ["park guell", "park güell", "gaudi", "mosaic", "trencadis"],
                    "category": "park",
                    "coordinates": {"lat": 41.4145, "lng": 2.1527},
                    "cloudinary_urls": [],
                    "description": "Colorful park with Gaudí mosaics"
                },
                {
                    "name": "Casa Batlló",
                    "keywords": ["casa batllo", "casa batlló", "gaudi", "modernisme", "dragon house"],
                    "category": "architecture",
                    "coordinates": {"lat": 41.3916, "lng": 2.1649},
                    "cloudinary_urls": [],
                    "description": "Modernist building by Gaudí"
                },
                {
                    "name": "La Rambla",
                    "keywords": ["la rambla", "las ramblas", "street", "pedestrian", "boqueria"],
                    "category": "street",
                    "coordinates": {"lat": 41.3809, "lng": 2.1734},
                    "cloudinary_urls": [],
                    "description": "Famous tree-lined pedestrian street"
                }
            ]
        },
        {
            "city": "Amsterdam",
            "country": "Netherlands",
            "monuments": [
                {
                    "name": "Anne Frank House",
                    "keywords": ["anne frank house", "museum", "world war", "jewish", "hiding place"],
                    "category": "museum",
                    "coordinates": {"lat": 52.3752, "lng": 4.8840},
                    "cloudinary_urls": [],
                    "description": "Historic house and museum"
                },
                {
                    "name": "Rijksmuseum",
                    "keywords": ["rijksmuseum", "rembrandt", "vermeer", "dutch masters", "art museum"],
                    "category": "museum",
                    "coordinates": {"lat": 52.3600, "lng": 4.8852},
                    "cloudinary_urls": [],
                    "description": "National museum with Dutch art"
                },
                {
                    "name": "Canals of Amsterdam",
                    "keywords": ["amsterdam canals", "canal ring", "grachtengordel", "unesco", "waterways"],
                    "category": "waterway",
                    "coordinates": {"lat": 52.3676, "lng": 4.9041},
                    "cloudinary_urls": [],
                    "description": "Historic canal system, UNESCO site"
                }
            ]
        },
        
        # ASIE
        {
            "city": "Tokyo",
            "country": "Japan",
            "monuments": [
                {
                    "name": "Senso-ji Temple",
                    "keywords": ["sensoji", "senso-ji", "asakusa", "buddhist temple", "kaminarimon gate"],
                    "category": "religious",
                    "coordinates": {"lat": 35.7148, "lng": 139.7967},
                    "cloudinary_urls": [],
                    "description": "Ancient Buddhist temple in Asakusa"
                },
                {
                    "name": "Tokyo Tower",
                    "keywords": ["tokyo tower", "red tower", "observation", "eiffel inspired"],
                    "category": "modern",
                    "coordinates": {"lat": 35.6586, "lng": 139.7454},
                    "cloudinary_urls": [],
                    "description": "Red steel tower, Tokyo landmark"
                },
                {
                    "name": "Shibuya Crossing",
                    "keywords": ["shibuya crossing", "scramble crossing", "busy intersection", "neon lights"],
                    "category": "urban",
                    "coordinates": {"lat": 35.6595, "lng": 139.7004},
                    "cloudinary_urls": [],
                    "description": "World's busiest pedestrian crossing"
                },
                {
                    "name": "Meiji Shrine",
                    "keywords": ["meiji shrine", "meiji jingu", "shinto", "forest", "harajuku"],
                    "category": "religious",
                    "coordinates": {"lat": 35.6764, "lng": 139.6993},
                    "cloudinary_urls": [],
                    "description": "Shinto shrine in forested park"
                }
            ]
        },
        {
            "city": "Bangkok",
            "country": "Thailand",
            "monuments": [
                {
                    "name": "Grand Palace",
                    "keywords": ["grand palace", "wat phra kaew", "emerald buddha", "royal palace", "bangkok palace"],
                    "category": "palace",
                    "coordinates": {"lat": 13.7500, "lng": 100.4914},
                    "cloudinary_urls": [],
                    "description": "Ornate royal palace complex"
                },
                {
                    "name": "Wat Arun",
                    "keywords": ["wat arun", "temple of dawn", "chao phraya", "porcelain temple"],
                    "category": "religious",
                    "coordinates": {"lat": 13.7437, "lng": 100.4887},
                    "cloudinary_urls": [],
                    "description": "Temple of Dawn on Chao Phraya River"
                },
                {
                    "name": "Wat Pho",
                    "keywords": ["wat pho", "reclining buddha", "temple", "massage school"],
                    "category": "religious",
                    "coordinates": {"lat": 13.7465, "lng": 100.4927},
                    "cloudinary_urls": [],
                    "description": "Temple with giant reclining Buddha"
                }
            ]
        },
        {
            "city": "Dubai",
            "country": "United Arab Emirates",
            "monuments": [
                {
                    "name": "Burj Khalifa",
                    "keywords": ["burj khalifa", "tallest building", "skyscraper", "observation deck"],
                    "category": "modern",
                    "coordinates": {"lat": 25.1972, "lng": 55.2744},
                    "cloudinary_urls": [],
                    "description": "World's tallest building"
                },
                {
                    "name": "Burj Al Arab",
                    "keywords": ["burj al arab", "sail hotel", "luxury hotel", "jumeirah"],
                    "category": "modern",
                    "coordinates": {"lat": 25.1413, "lng": 55.1853},
                    "cloudinary_urls": [],
                    "description": "Luxury hotel shaped like sail"
                },
                {
                    "name": "Palm Jumeirah",
                    "keywords": ["palm jumeirah", "artificial island", "palm island", "atlantis"],
                    "category": "modern",
                    "coordinates": {"lat": 25.1124, "lng": 55.1390},
                    "cloudinary_urls": [],
                    "description": "Artificial palm-shaped island"
                }
            ]
        },
        {
            "city": "Istanbul",
            "country": "Turkey",
            "monuments": [
                {
                    "name": "Hagia Sophia",
                    "keywords": ["hagia sophia", "ayasofya", "byzantine", "mosque", "museum"],
                    "category": "religious",
                    "coordinates": {"lat": 41.0086, "lng": 28.9802},
                    "cloudinary_urls": [],
                    "description": "Historic Byzantine cathedral turned mosque"
                },
                {
                    "name": "Blue Mosque",
                    "keywords": ["blue mosque", "sultan ahmed mosque", "six minarets", "ottoman"],
                    "category": "religious",
                    "coordinates": {"lat": 41.0054, "lng": 28.9768},
                    "cloudinary_urls": [],
                    "description": "Ottoman mosque with blue tiles"
                },
                {
                    "name": "Topkapi Palace",
                    "keywords": ["topkapi palace", "ottoman palace", "harem", "treasury"],
                    "category": "palace",
                    "coordinates": {"lat": 41.0115, "lng": 28.9833},
                    "cloudinary_urls": [],
                    "description": "Ottoman palace and museum"
                },
                {
                    "name": "Grand Bazaar",
                    "keywords": ["grand bazaar", "kapali carsi", "covered market", "souk"],
                    "category": "market",
                    "coordinates": {"lat": 41.0108, "lng": 28.9680},
                    "cloudinary_urls": [],
                    "description": "Historic covered market"
                }
            ]
        },
        {
            "city": "Singapore",
            "country": "Singapore",
            "monuments": [
                {
                    "name": "Marina Bay Sands",
                    "keywords": ["marina bay sands", "infinity pool", "skypark", "casino"],
                    "category": "modern",
                    "coordinates": {"lat": 1.2834, "lng": 103.8607},
                    "cloudinary_urls": [],
                    "description": "Iconic hotel with rooftop pool"
                },
                {
                    "name": "Gardens by the Bay",
                    "keywords": ["gardens by the bay", "supertrees", "cloud forest", "flower dome"],
                    "category": "park",
                    "coordinates": {"lat": 1.2816, "lng": 103.8636},
                    "cloudinary_urls": [],
                    "description": "Futuristic gardens with Supertrees"
                },
                {
                    "name": "Merlion",
                    "keywords": ["merlion", "lion fish", "statue", "symbol", "marina bay"],
                    "category": "monument",
                    "coordinates": {"lat": 1.2868, "lng": 103.8545},
                    "cloudinary_urls": [],
                    "description": "Iconic lion-fish statue"
                }
            ]
        },
        
        # AMÉRIQUES
        {
            "city": "New York",
            "country": "United States",
            "monuments": [
                {
                    "name": "Statue of Liberty",
                    "keywords": ["statue of liberty", "liberty island", "lady liberty", "crown", "torch"],
                    "category": "monument",
                    "coordinates": {"lat": 40.6892, "lng": -74.0445},
                    "cloudinary_urls": [],
                    "description": "Symbol of freedom and democracy"
                },
                {
                    "name": "Empire State Building",
                    "keywords": ["empire state building", "skyscraper", "art deco", "observation deck"],
                    "category": "architecture",
                    "coordinates": {"lat": 40.7484, "lng": -73.9857},
                    "cloudinary_urls": [],
                    "description": "Iconic Art Deco skyscraper"
                },
                {
                    "name": "Brooklyn Bridge",
                    "keywords": ["brooklyn bridge", "suspension bridge", "east river", "gothic arches"],
                    "category": "bridge",
                    "coordinates": {"lat": 40.7061, "lng": -73.9969},
                    "cloudinary_urls": [],
                    "description": "Historic suspension bridge"
                },
                {
                    "name": "Times Square",
                    "keywords": ["times square", "broadway", "neon lights", "billboards", "crossroads"],
                    "category": "urban",
                    "coordinates": {"lat": 40.7580, "lng": -73.9855},
                    "cloudinary_urls": [],
                    "description": "Bright commercial intersection"
                }
            ]
        },
        {
            "city": "Rio de Janeiro",
            "country": "Brazil",
            "monuments": [
                {
                    "name": "Christ the Redeemer",
                    "keywords": ["christ the redeemer", "cristo redentor", "corcovado", "art deco statue"],
                    "category": "monument",
                    "coordinates": {"lat": -22.9519, "lng": -43.2105},
                    "cloudinary_urls": [],
                    "description": "Iconic Art Deco Jesus statue"
                },
                {
                    "name": "Sugarloaf Mountain",
                    "keywords": ["sugarloaf", "pao de acucar", "cable car", "guanabara bay"],
                    "category": "nature",
                    "coordinates": {"lat": -22.9489, "lng": -43.1575},
                    "cloudinary_urls": [],
                    "description": "Peak with cable car access"
                },
                {
                    "name": "Copacabana Beach",
                    "keywords": ["copacabana", "beach", "praia", "atlantic ocean", "boardwalk"],
                    "category": "beach",
                    "coordinates": {"lat": -22.9711, "lng": -43.1822},
                    "cloudinary_urls": [],
                    "description": "Famous curved beach"
                }
            ]
        },
        
        # AFRIQUE & MOYEN-ORIENT
        {
            "city": "Cairo",
            "country": "Egypt",
            "monuments": [
                {
                    "name": "Pyramids of Giza",
                    "keywords": ["pyramids", "giza", "great pyramid", "cheops", "khufu", "sphinx"],
                    "category": "ancient",
                    "coordinates": {"lat": 29.9792, "lng": 31.1342},
                    "cloudinary_urls": [],
                    "description": "Ancient Egyptian pyramids and Sphinx"
                },
                {
                    "name": "Egyptian Museum",
                    "keywords": ["egyptian museum", "tahrir square", "tutankhamun", "mummies", "antiquities"],
                    "category": "museum",
                    "coordinates": {"lat": 30.0478, "lng": 31.2336},
                    "cloudinary_urls": [],
                    "description": "Museum of ancient Egyptian artifacts"
                },
                {
                    "name": "Khan el-Khalili",
                    "keywords": ["khan el khalili", "bazaar", "souk", "market", "islamic cairo"],
                    "category": "market",
                    "coordinates": {"lat": 30.0475, "lng": 31.2627},
                    "cloudinary_urls": [],
                    "description": "Historic bazaar in Islamic Cairo"
                },
                {
                    "name": "Citadel of Cairo",
                    "keywords": ["cairo citadel", "saladin citadel", "mohamed ali mosque", "fortress"],
                    "category": "fortress",
                    "coordinates": {"lat": 30.0296, "lng": 31.2600},
                    "cloudinary_urls": [],
                    "description": "Medieval Islamic fortification"
                }
            ]
        },
        {
            "city": "Marrakech",
            "country": "Morocco",
            "monuments": [
                {
                    "name": "Jemaa el-Fnaa",
                    "keywords": ["jemaa el fnaa", "djemaa", "main square", "medina", "souk"],
                    "category": "square",
                    "coordinates": {"lat": 31.6259, "lng": -7.9893},
                    "cloudinary_urls": [],
                    "description": "Bustling square in old medina"
                },
                {
                    "name": "Koutoubia Mosque",
                    "keywords": ["koutoubia", "mosque", "minaret", "almohad", "landmark"],
                    "category": "religious",
                    "coordinates": {"lat": 31.6236, "lng": -7.9930},
                    "cloudinary_urls": [],
                    "description": "Largest mosque with iconic minaret"
                },
                {
                    "name": "Majorelle Garden",
                    "keywords": ["majorelle garden", "yves saint laurent", "blue garden", "jardin"],
                    "category": "garden",
                    "coordinates": {"lat": 31.6414, "lng": -8.0034},
                    "cloudinary_urls": [],
                    "description": "Botanical garden with cobalt blue buildings"
                }
            ]
        },
        {
            "city": "Cape Town",
            "country": "South Africa",
            "monuments": [
                {
                    "name": "Table Mountain",
                    "keywords": ["table mountain", "cable car", "flat top", "seven wonders"],
                    "category": "nature",
                    "coordinates": {"lat": -33.9628, "lng": 18.4098},
                    "cloudinary_urls": [],
                    "description": "Flat-topped mountain overlooking city"
                },
                {
                    "name": "Robben Island",
                    "keywords": ["robben island", "nelson mandela", "prison", "apartheid", "unesco"],
                    "category": "historic",
                    "coordinates": {"lat": -33.8070, "lng": 18.3696},
                    "cloudinary_urls": [],
                    "description": "Historic prison island, UNESCO site"
                },
                {
                    "name": "V&A Waterfront",
                    "keywords": ["v&a waterfront", "victoria alfred", "harbor", "shopping", "aquarium"],
                    "category": "waterfront",
                    "coordinates": {"lat": -33.9029, "lng": 18.4194},
                    "cloudinary_urls": [],
                    "description": "Historic harbor and shopping complex"
                }
            ]
        },
        
        # OCÉANIE
        {
            "city": "Sydney",
            "country": "Australia",
            "monuments": [
                {
                    "name": "Sydney Opera House",
                    "keywords": ["sydney opera house", "opera", "harbour", "sail design", "unesco"],
                    "category": "architecture",
                    "coordinates": {"lat": -33.8568, "lng": 151.2153},
                    "cloudinary_urls": [],
                    "description": "Iconic sail-shaped performing arts center"
                },
                {
                    "name": "Sydney Harbour Bridge",
                    "keywords": ["harbour bridge", "coat hanger", "steel arch", "bridge climb"],
                    "category": "bridge",
                    "coordinates": {"lat": -33.8523, "lng": 151.2108},
                    "cloudinary_urls": [],
                    "description": "Steel arch bridge, engineering marvel"
                },
                {
                    "name": "Bondi Beach",
                    "keywords": ["bondi beach", "surf", "lifesavers", "coastal walk"],
                    "category": "beach",
                    "coordinates": {"lat": -33.8915, "lng": 151.2767},
                    "cloudinary_urls": [],
                    "description": "Famous surf beach"
                }
            ]
        },
        
        # PLUS DE DESTINATIONS EUROPÉENNES
        {
            "city": "Berlin",
            "country": "Germany",
            "monuments": [
                {
                    "name": "Brandenburg Gate",
                    "keywords": ["brandenburg gate", "brandenburger tor", "neoclassical", "pariser platz"],
                    "category": "monument",
                    "coordinates": {"lat": 52.5163, "lng": 13.3777},
                    "cloudinary_urls": [],
                    "description": "Neoclassical triumphal arch"
                },
                {
                    "name": "Berlin Wall Memorial",
                    "keywords": ["berlin wall", "east side gallery", "cold war", "graffiti"],
                    "category": "historic",
                    "coordinates": {"lat": 52.5351, "lng": 13.3903},
                    "cloudinary_urls": [],
                    "description": "Remains of Cold War barrier"
                },
                {
                    "name": "Reichstag",
                    "keywords": ["reichstag", "bundestag", "glass dome", "parliament"],
                    "category": "government",
                    "coordinates": {"lat": 52.5186, "lng": 13.3761},
                    "cloudinary_urls": [],
                    "description": "Parliament building with glass dome"
                }
            ]
        },
        {
            "city": "Prague",
            "country": "Czech Republic",
            "monuments": [
                {
                    "name": "Charles Bridge",
                    "keywords": ["charles bridge", "karluv most", "vltava", "gothic bridge", "statues"],
                    "category": "bridge",
                    "coordinates": {"lat": 50.0865, "lng": 14.4114},
                    "cloudinary_urls": [],
                    "description": "Historic bridge with baroque statues"
                },
                {
                    "name": "Prague Castle",
                    "keywords": ["prague castle", "prazsky hrad", "st vitus", "largest castle"],
                    "category": "castle",
                    "coordinates": {"lat": 50.0910, "lng": 14.4016},
                    "cloudinary_urls": [],
                    "description": "Largest ancient castle complex"
                },
                {
                    "name": "Old Town Square",
                    "keywords": ["old town square", "astronomical clock", "staromestske namesti"],
                    "category": "square",
                    "coordinates": {"lat": 50.0875, "lng": 14.4213},
                    "cloudinary_urls": [],
                    "description": "Historic square with astronomical clock"
                }
            ]
        },
        {
            "city": "Vienna",
            "country": "Austria",
            "monuments": [
                {
                    "name": "Schönbrunn Palace",
                    "keywords": ["schonbrunn", "schönbrunn", "palace", "gardens", "habsburgs"],
                    "category": "palace",
                    "coordinates": {"lat": 48.1848, "lng": 16.3121},
                    "cloudinary_urls": [],
                    "description": "Former Habsburg summer residence"
                },
                {
                    "name": "St. Stephen's Cathedral",
                    "keywords": ["stephansdom", "st stephen", "gothic cathedral", "vienna cathedral"],
                    "category": "religious",
                    "coordinates": {"lat": 48.2082, "lng": 16.3738},
                    "cloudinary_urls": [],
                    "description": "Gothic cathedral in city center"
                }
            ]
        },
        {
            "city": "Athens",
            "country": "Greece",
            "monuments": [
                {
                    "name": "Acropolis",
                    "keywords": ["acropolis", "parthenon", "ancient greece", "unesco", "athena"],
                    "category": "ancient",
                    "coordinates": {"lat": 37.9715, "lng": 23.7267},
                    "cloudinary_urls": [],
                    "description": "Ancient citadel with Parthenon"
                },
                {
                    "name": "Temple of Olympian Zeus",
                    "keywords": ["olympian zeus", "temple", "columns", "ancient athens"],
                    "category": "ancient",
                    "coordinates": {"lat": 37.9693, "lng": 23.7330},
                    "cloudinary_urls": [],
                    "description": "Colossal ruined temple"
                }
            ]
        },
        {
            "city": "Lisbon",
            "country": "Portugal",
            "monuments": [
                {
                    "name": "Belém Tower",
                    "keywords": ["belem tower", "torre de belem", "tagus", "manueline", "unesco"],
                    "category": "fortress",
                    "coordinates": {"lat": 38.6916, "lng": -9.2160},
                    "cloudinary_urls": [],
                    "description": "16th-century fortified tower"
                },
                {
                    "name": "Jerónimos Monastery",
                    "keywords": ["jeronimos", "mosteiro", "monastery", "manueline", "vasco da gama"],
                    "category": "religious",
                    "coordinates": {"lat": 38.6979, "lng": -9.2063},
                    "cloudinary_urls": [],
                    "description": "Monastery with Manueline architecture"
                }
            ]
        },
        
        # ASIE - SUITE
        {
            "city": "Hong Kong",
            "country": "China",
            "monuments": [
                {
                    "name": "Victoria Peak",
                    "keywords": ["victoria peak", "the peak", "peak tram", "skyline view"],
                    "category": "viewpoint",
                    "coordinates": {"lat": 22.2711, "lng": 114.1489},
                    "cloudinary_urls": [],
                    "description": "Mountain with panoramic city views"
                },
                {
                    "name": "Tian Tan Buddha",
                    "keywords": ["big buddha", "tian tan", "lantau island", "bronze statue"],
                    "category": "religious",
                    "coordinates": {"lat": 22.2543, "lng": 113.9046},
                    "cloudinary_urls": [],
                    "description": "Giant bronze Buddha statue"
                }
            ]
        },
        {
            "city": "Seoul",
            "country": "South Korea",
            "monuments": [
                {
                    "name": "Gyeongbokgung Palace",
                    "keywords": ["gyeongbokgung", "palace", "joseon dynasty", "changing guard"],
                    "category": "palace",
                    "coordinates": {"lat": 37.5796, "lng": 126.9770},
                    "cloudinary_urls": [],
                    "description": "Main royal palace of Joseon dynasty"
                },
                {
                    "name": "N Seoul Tower",
                    "keywords": ["namsan tower", "n seoul tower", "observation", "love locks"],
                    "category": "modern",
                    "coordinates": {"lat": 37.5512, "lng": 126.9882},
                    "cloudinary_urls": [],
                    "description": "Communication tower with observation deck"
                }
            ]
        },
        {
            "city": "Bali",
            "country": "Indonesia",
            "monuments": [
                {
                    "name": "Tanah Lot Temple",
                    "keywords": ["tanah lot", "sea temple", "rock formation", "sunset", "hindu"],
                    "category": "religious",
                    "coordinates": {"lat": -8.6212, "lng": 115.0869},
                    "cloudinary_urls": [],
                    "description": "Temple on rock formation in sea"
                },
                {
                    "name": "Uluwatu Temple",
                    "keywords": ["uluwatu", "pura luhur", "cliff temple", "kecak dance"],
                    "category": "religious",
                    "coordinates": {"lat": -8.8290, "lng": 115.0849},
                    "cloudinary_urls": [],
                    "description": "Clifftop temple overlooking ocean"
                }
            ]
        },
        {
            "city": "Kyoto",
            "country": "Japan",
            "monuments": [
                {
                    "name": "Fushimi Inari Shrine",
                    "keywords": ["fushimi inari", "torii gates", "red gates", "thousands gates"],
                    "category": "religious",
                    "coordinates": {"lat": 34.9671, "lng": 135.7727},
                    "cloudinary_urls": [],
                    "description": "Shrine with thousands of torii gates"
                },
                {
                    "name": "Kinkaku-ji",
                    "keywords": ["kinkaku-ji", "golden pavilion", "zen temple", "gold leaf"],
                    "category": "religious",
                    "coordinates": {"lat": 35.0394, "lng": 135.7292},
                    "cloudinary_urls": [],
                    "description": "Golden pavilion Zen temple"
                },
                {
                    "name": "Arashiyama Bamboo Grove",
                    "keywords": ["arashiyama", "bamboo forest", "bamboo grove", "sagano"],
                    "category": "nature",
                    "coordinates": {"lat": 35.0170, "lng": 135.6719},
                    "cloudinary_urls": [],
                    "description": "Towering bamboo forest path"
                }
            ]
        },
        {
            "city": "Mumbai",
            "country": "India",
            "monuments": [
                {
                    "name": "Gateway of India",
                    "keywords": ["gateway of india", "arch", "bombay", "british raj", "taj hotel"],
                    "category": "monument",
                    "coordinates": {"lat": 18.9220, "lng": 72.8347},
                    "cloudinary_urls": [],
                    "description": "Arch monument on Mumbai Harbor"
                },
                {
                    "name": "Taj Mahal Palace Hotel",
                    "keywords": ["taj mahal palace", "heritage hotel", "luxury", "colaba"],
                    "category": "architecture",
                    "coordinates": {"lat": 18.9217, "lng": 72.8331},
                    "cloudinary_urls": [],
                    "description": "Iconic heritage luxury hotel"
                }
            ]
        },
        {
            "city": "Delhi",
            "country": "India",
            "monuments": [
                {
                    "name": "Red Fort",
                    "keywords": ["red fort", "lal qila", "mughal", "unesco", "sandstone"],
                    "category": "fortress",
                    "coordinates": {"lat": 28.6562, "lng": 77.2410},
                    "cloudinary_urls": [],
                    "description": "Historic Mughal fort"
                },
                {
                    "name": "Qutub Minar",
                    "keywords": ["qutub minar", "qutab", "minaret", "unesco", "tallest brick"],
                    "category": "monument",
                    "coordinates": {"lat": 28.5244, "lng": 77.1855},
                    "cloudinary_urls": [],
                    "description": "Tallest brick minaret in world"
                },
                {
                    "name": "India Gate",
                    "keywords": ["india gate", "war memorial", "rajpath", "all india war"],
                    "category": "monument",
                    "coordinates": {"lat": 28.6129, "lng": 77.2295},
                    "cloudinary_urls": [],
                    "description": "War memorial archway"
                }
            ]
        },
        {
            "city": "Jerusalem",
            "country": "Israel",
            "monuments": [
                {
                    "name": "Western Wall",
                    "keywords": ["western wall", "wailing wall", "kotel", "temple mount", "holy site"],
                    "category": "religious",
                    "coordinates": {"lat": 31.7767, "lng": 35.2345},
                    "cloudinary_urls": [],
                    "description": "Sacred Jewish prayer site"
                },
                {
                    "name": "Dome of the Rock",
                    "keywords": ["dome of the rock", "golden dome", "temple mount", "islamic shrine"],
                    "category": "religious",
                    "coordinates": {"lat": 31.7780, "lng": 35.2354},
                    "cloudinary_urls": [],
                    "description": "Islamic shrine with golden dome"
                },
                {
                    "name": "Church of the Holy Sepulchre",
                    "keywords": ["holy sepulchre", "christian", "crucifixion", "resurrection", "church"],
                    "category": "religious",
                    "coordinates": {"lat": 31.7784, "lng": 35.2297},
                    "cloudinary_urls": [],
                    "description": "Church at site of Jesus's crucifixion"
                }
            ]
        },
        
        # AMÉRIQUES - SUITE
        {
            "city": "Los Angeles",
            "country": "United States",
            "monuments": [
                {
                    "name": "Hollywood Sign",
                    "keywords": ["hollywood sign", "mount lee", "landmark", "white letters"],
                    "category": "monument",
                    "coordinates": {"lat": 34.1341, "lng": -118.3215},
                    "cloudinary_urls": [],
                    "description": "Iconic white letter sign on hillside"
                },
                {
                    "name": "Griffith Observatory",
                    "keywords": ["griffith observatory", "planetarium", "hollywood hills", "view"],
                    "category": "science",
                    "coordinates": {"lat": 34.1184, "lng": -118.3004},
                    "cloudinary_urls": [],
                    "description": "Observatory with city views"
                }
            ]
        },
        {
            "city": "San Francisco",
            "country": "United States",
            "monuments": [
                {
                    "name": "Golden Gate Bridge",
                    "keywords": ["golden gate bridge", "suspension bridge", "art deco", "orange bridge"],
                    "category": "bridge",
                    "coordinates": {"lat": 37.8199, "lng": -122.4783},
                    "cloudinary_urls": [],
                    "description": "Iconic orange suspension bridge"
                },
                {
                    "name": "Alcatraz Island",
                    "keywords": ["alcatraz", "prison island", "the rock", "federal prison"],
                    "category": "historic",
                    "coordinates": {"lat": 37.8267, "lng": -122.4230},
                    "cloudinary_urls": [],
                    "description": "Former federal prison island"
                }
            ]
        },
        {
            "city": "Las Vegas",
            "country": "United States",
            "monuments": [
                {
                    "name": "Las Vegas Strip",
                    "keywords": ["las vegas strip", "casino", "neon lights", "hotels", "entertainment"],
                    "category": "urban",
                    "coordinates": {"lat": 36.1147, "lng": -115.1728},
                    "cloudinary_urls": [],
                    "description": "Famous boulevard with casinos and hotels"
                },
                {
                    "name": "Bellagio Fountains",
                    "keywords": ["bellagio fountains", "water show", "choreographed", "music"],
                    "category": "attraction",
                    "coordinates": {"lat": 36.1129, "lng": -115.1765},
                    "cloudinary_urls": [],
                    "description": "Choreographed fountain show"
                }
            ]
        },
        {
            "city": "Mexico City",
            "country": "Mexico",
            "monuments": [
                {
                    "name": "Zócalo",
                    "keywords": ["zocalo", "plaza de la constitucion", "main square", "cathedral"],
                    "category": "square",
                    "coordinates": {"lat": 19.4326, "lng": -99.1332},
                    "cloudinary_urls": [],
                    "description": "Main square, one of world's largest"
                },
                {
                    "name": "Templo Mayor",
                    "keywords": ["templo mayor", "aztec temple", "ruins", "archaeological"],
                    "category": "ancient",
                    "coordinates": {"lat": 19.4352, "lng": -99.1312},
                    "cloudinary_urls": [],
                    "description": "Main temple of Aztec capital"
                }
            ]
        },
        {
            "city": "Buenos Aires",
            "country": "Argentina",
            "monuments": [
                {
                    "name": "Obelisco",
                    "keywords": ["obelisco", "obelisk", "9 de julio", "landmark"],
                    "category": "monument",
                    "coordinates": {"lat": -34.6037, "lng": -58.3816},
                    "cloudinary_urls": [],
                    "description": "Iconic obelisk on widest avenue"
                },
                {
                    "name": "La Boca",
                    "keywords": ["la boca", "caminito", "colorful houses", "tango", "neighborhood"],
                    "category": "neighborhood",
                    "coordinates": {"lat": -34.6346, "lng": -58.3630},
                    "cloudinary_urls": [],
                    "description": "Colorful neighborhood, birthplace of tango"
                }
            ]
        },
        {
            "city": "Lima",
            "country": "Peru",
            "monuments": [
                {
                    "name": "Plaza Mayor",
                    "keywords": ["plaza mayor", "plaza de armas", "colonial", "cathedral"],
                    "category": "square",
                    "coordinates": {"lat": -12.0464, "lng": -77.0428},
                    "cloudinary_urls": [],
                    "description": "Historic colonial square"
                },
                {
                    "name": "Huaca Pucllana",
                    "keywords": ["huaca pucllana", "pre-inca", "pyramid", "archaeological site"],
                    "category": "ancient",
                    "coordinates": {"lat": -12.1096, "lng": -77.0327},
                    "cloudinary_urls": [],
                    "description": "Pre-Inca pyramid in city center"
                }
            ]
        },
        {
            "city": "Cusco",
            "country": "Peru",
            "monuments": [
                {
                    "name": "Machu Picchu",
                    "keywords": ["machu picchu", "inca", "lost city", "unesco", "ruins"],
                    "category": "ancient",
                    "coordinates": {"lat": -13.1631, "lng": -72.5450},
                    "cloudinary_urls": [],
                    "description": "Ancient Inca citadel in mountains"
                },
                {
                    "name": "Plaza de Armas Cusco",
                    "keywords": ["plaza de armas", "cusco square", "colonial", "cathedral"],
                    "category": "square",
                    "coordinates": {"lat": -13.5170, "lng": -71.9785},
                    "cloudinary_urls": [],
                    "description": "Main square of former Inca capital"
                }
            ]
        },
        
        # PLUS D'ASIE & OCÉANIE
        {
            "city": "Hanoi",
            "country": "Vietnam",
            "monuments": [
                {
                    "name": "Hoan Kiem Lake",
                    "keywords": ["hoan kiem", "lake of returned sword", "turtle tower", "red bridge"],
                    "category": "lake",
                    "coordinates": {"lat": 21.0285, "lng": 105.8542},
                    "cloudinary_urls": [],
                    "description": "Historic lake in city center"
                },
                {
                    "name": "Ho Chi Minh Mausoleum",
                    "keywords": ["ho chi minh mausoleum", "ba dinh square", "preserved body"],
                    "category": "monument",
                    "coordinates": {"lat": 21.0369, "lng": 105.8345},
                    "cloudinary_urls": [],
                    "description": "Mausoleum of Vietnamese leader"
                }
            ]
        },
        {
            "city": "Kuala Lumpur",
            "country": "Malaysia",
            "monuments": [
                {
                    "name": "Petronas Twin Towers",
                    "keywords": ["petronas", "twin towers", "klcc", "skybridge", "tallest twin"],
                    "category": "modern",
                    "coordinates": {"lat": 3.1579, "lng": 101.7116},
                    "cloudinary_urls": [],
                    "description": "Iconic twin skyscrapers"
                },
                {
                    "name": "Batu Caves",
                    "keywords": ["batu caves", "hindu shrine", "limestone caves", "golden statue"],
                    "category": "religious",
                    "coordinates": {"lat": 3.2379, "lng": 101.6840},
                    "cloudinary_urls": [],
                    "description": "Hindu shrine in limestone caves"
                }
            ]
        },
        {
            "city": "Phuket",
            "country": "Thailand",
            "monuments": [
                {
                    "name": "Big Buddha",
                    "keywords": ["big buddha", "phuket buddha", "white marble", "nakkerd hills"],
                    "category": "religious",
                    "coordinates": {"lat": 7.8913, "lng": 98.3081},
                    "cloudinary_urls": [],
                    "description": "Giant white marble Buddha statue"
                },
                {
                    "name": "Patong Beach",
                    "keywords": ["patong beach", "nightlife", "beach", "andaman sea"],
                    "category": "beach",
                    "coordinates": {"lat": 7.8964, "lng": 98.2965},
                    "cloudinary_urls": [],
                    "description": "Popular beach with nightlife"
                }
            ]
        },
        {
            "city": "Auckland",
            "country": "New Zealand",
            "monuments": [
                {
                    "name": "Sky Tower",
                    "keywords": ["sky tower", "observation deck", "tallest", "bungee jump"],
                    "category": "modern",
                    "coordinates": {"lat": -36.8485, "lng": 174.7633},
                    "cloudinary_urls": [],
                    "description": "Tallest freestanding structure in southern hemisphere"
                },
                {
                    "name": "Auckland Harbour Bridge",
                    "keywords": ["harbour bridge", "waitemata harbour", "bridge climb"],
                    "category": "bridge",
                    "coordinates": {"lat": -36.8252, "lng": 174.7489},
                    "cloudinary_urls": [],
                    "description": "Eight-lane motorway bridge"
                }
            ]
        },
        {
            "city": "Queenstown",
            "country": "New Zealand",
            "monuments": [
                {
                    "name": "Milford Sound",
                    "keywords": ["milford sound", "fiordland", "fjord", "rainforest", "unesco"],
                    "category": "nature",
                    "coordinates": {"lat": -44.6719, "lng": 167.9260},
                    "cloudinary_urls": [],
                    "description": "Stunning fjord with waterfalls and mountains"
                },
                {
                    "name": "The Remarkables",
                    "keywords": ["remarkables", "ski", "mountain range", "alpine"],
                    "category": "nature",
                    "coordinates": {"lat": -45.0302, "lng": 168.8130},
                    "cloudinary_urls": [],
                    "description": "Mountain range with skiing"
                }
            ]
        },
        {
            "city": "Melbourne",
            "country": "Australia",
            "monuments": [
                {
                    "name": "Federation Square",
                    "keywords": ["federation square", "cultural precinct", "modern architecture"],
                    "category": "urban",
                    "coordinates": {"lat": -37.8180, "lng": 144.9691},
                    "cloudinary_urls": [],
                    "description": "Cultural and architectural landmark"
                },
                {
                    "name": "Great Ocean Road",
                    "keywords": ["great ocean road", "twelve apostles", "coastal drive", "limestone"],
                    "category": "nature",
                    "coordinates": {"lat": -38.6656, "lng": 143.1048},
                    "cloudinary_urls": [],
                    "description": "Scenic coastal drive with rock formations"
                }
            ]
        }
    ]
    
    # Insérer les données
    inserted_count = 0
    for destination in monuments_data:
        city = destination["city"]
        country = destination["country"]
        
        for monument in destination["monuments"]:
            document = {
                "city": city,
                "country": country,
                "monument_name": monument["name"],
                "keywords": monument["keywords"],
                "category": monument["category"],
                "coordinates": monument.get("coordinates", {}),
                "cloudinary_urls": monument.get("cloudinary_urls", []),
                "description": monument.get("description", ""),
                "created_at": datetime.now(timezone.utc),
                "updated_at": datetime.now(timezone.utc)
            }
            
            # Upsert pour éviter doublons
            monuments_collection.update_one(
                {"city": city, "monument_name": monument["name"]},
                {"$set": document},
                upsert=True
            )
            inserted_count += 1
    
    print(f"✅ Successfully seeded {inserted_count} monuments across {len(monuments_data)} cities")
    print(f"📊 Database: {DB_NAME}.monuments_db")
    
    # Statistiques
    total_monuments = monuments_collection.count_documents({})
    cities_count = len(monuments_collection.distinct("city"))
    countries_count = len(monuments_collection.distinct("country"))
    
    print(f"\n📈 Statistics:")
    print(f"   - Total monuments: {total_monuments}")
    print(f"   - Cities covered: {cities_count}")
    print(f"   - Countries covered: {countries_count}")
    
    # Afficher quelques exemples
    print(f"\n🏛️ Sample monuments:")
    for monument in monuments_collection.find().limit(5):
        print(f"   - {monument['monument_name']} ({monument['city']}, {monument['country']})")
    
    client.close()
    return True


if __name__ == "__main__":
    print("🚀 Starting monuments database seeding...")
    success = seed_monuments_db()
    if success:
        print("\n✅ Monuments database ready!")
        print("📝 Use this in multi_image_engine.py to prioritize curated images")
    else:
        print("\n❌ Failed to seed monuments database")
