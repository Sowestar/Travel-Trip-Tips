"""
🌍 SYSTÈME DE CARROUSEL D'IMAGES PAR PAYS
==========================================

Pour les villes hors top 50, ce système fournit un carrousel d'images
pertinentes basées sur le pays, pré-sélectionnées et cachées sur Cloudinary.

Chaque pays possède 5-8 images représentatives (monuments, paysages, culture).
"""

# Images par pays (URLs Cloudinary - à configurer après upload)
COUNTRY_CAROUSELS = {
    "france": {
        "name": "France",
        "images": [
            {
                "title": "Tour Eiffel - Paris",
                "url": "https://images.unsplash.com/photo-1511739001486-6bfe10ce785f?w=800",
                "category": "monument"
            },
            {
                "title": "Château de Chambord - Loire",
                "url": "https://images.unsplash.com/photo-1502602898657-3e91760cbb34?w=800",
                "category": "architecture"
            },
            {
                "title": "Lavande en Provence",
                "url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=800",
                "category": "nature"
            },
            {
                "title": "Mont Saint-Michel",
                "url": "https://images.unsplash.com/photo-1502732643952-59d7d1e22f7d?w=800",
                "category": "monument"
            },
            {
                "title": "Côte d'Azur - Nice",
                "url": "https://images.unsplash.com/photo-1517760444937-f6397edcbbcd?w=800",
                "category": "nature"
            },
            {
                "title": "Versailles",
                "url": "https://images.unsplash.com/photo-1506973035872-a4ec16b8e8d9?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "italy": {
        "name": "Italie",
        "images": [
            {
                "title": "Colisée - Rome",
                "url": "https://images.unsplash.com/photo-1552832230-c0197dd311b5?w=800",
                "category": "monument"
            },
            {
                "title": "Canaux de Venise",
                "url": "https://images.unsplash.com/photo-1523906834658-6e24ef2386f9?w=800",
                "category": "architecture"
            },
            {
                "title": "Côte Amalfitaine",
                "url": "https://images.unsplash.com/photo-1534445538923-ab38438550d4?w=800",
                "category": "nature"
            },
            {
                "title": "Duomo di Milano",
                "url": "https://images.unsplash.com/photo-1513581166391-887a96ddeafd?w=800",
                "category": "architecture"
            },
            {
                "title": "Toscane - Collines",
                "url": "https://images.unsplash.com/photo-1499856871958-5b9627545d1a?w=800",
                "category": "nature"
            },
            {
                "title": "Vatican - Basilique",
                "url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=800",
                "category": "monument"
            }
        ]
    },
    
    "spain": {
        "name": "Espagne",
        "images": [
            {
                "title": "Sagrada Familia - Barcelona",
                "url": "https://images.unsplash.com/photo-1583422409516-2895a77efded?w=800",
                "category": "architecture"
            },
            {
                "title": "Alhambra - Granada",
                "url": "https://images.unsplash.com/photo-1558642891-54be180ea339?w=800",
                "category": "monument"
            },
            {
                "title": "Plaza de España - Sevilla",
                "url": "https://images.unsplash.com/photo-1558642452-9d2a7deb7f62?w=800",
                "category": "architecture"
            },
            {
                "title": "Park Güell - Barcelona",
                "url": "https://images.unsplash.com/photo-1511527661048-7fe73d85e9a4?w=800",
                "category": "nature"
            },
            {
                "title": "Palacio Real - Madrid",
                "url": "https://images.unsplash.com/photo-1539037116277-4db20889f2d4?w=800",
                "category": "monument"
            }
        ]
    },
    
    "germany": {
        "name": "Allemagne",
        "images": [
            {
                "title": "Porte de Brandebourg - Berlin",
                "url": "https://images.unsplash.com/photo-1560969184-10fe8719e047?w=800",
                "category": "monument"
            },
            {
                "title": "Château de Neuschwanstein",
                "url": "https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=800",
                "category": "architecture"
            },
            {
                "title": "Reichstag - Berlin",
                "url": "https://images.unsplash.com/photo-1517400508447-f8dd518b86db?w=800",
                "category": "architecture"
            },
            {
                "title": "Marienplatz - Munich",
                "url": "https://images.unsplash.com/photo-1595867818082-083862f3d630?w=800",
                "category": "monument"
            },
            {
                "title": "Forêt Noire",
                "url": "https://images.unsplash.com/photo-1513836279014-a89f7a76ae86?w=800",
                "category": "nature"
            }
        ]
    },
    
    "united_kingdom": {
        "name": "Royaume-Uni",
        "images": [
            {
                "title": "Big Ben - Londres",
                "url": "https://images.unsplash.com/photo-1513635269975-59663e0ac1ad?w=800",
                "category": "monument"
            },
            {
                "title": "Tower Bridge - Londres",
                "url": "https://images.unsplash.com/photo-1505761671935-60b3a7427bad?w=800",
                "category": "architecture"
            },
            {
                "title": "Stonehenge",
                "url": "https://images.unsplash.com/photo-1599833975787-5e93ce48d046?w=800",
                "category": "monument"
            },
            {
                "title": "Highlands - Écosse",
                "url": "https://images.unsplash.com/photo-1540658415523-75c2e48bc50d?w=800",
                "category": "nature"
            },
            {
                "title": "Buckingham Palace",
                "url": "https://images.unsplash.com/photo-1529655683826-aba9b3e77383?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "portugal": {
        "name": "Portugal",
        "images": [
            {
                "title": "Tour de Belém - Lisbonne",
                "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=800",
                "category": "monument"
            },
            {
                "title": "Tramway 28 - Lisbonne",
                "url": "https://images.unsplash.com/photo-1585208798174-6cedd86e2942?w=800",
                "category": "culture"
            },
            {
                "title": "Palais de Pena - Sintra",
                "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=800",
                "category": "architecture"
            },
            {
                "title": "Plage de l'Algarve",
                "url": "https://images.unsplash.com/photo-1542586892-be1e49c2c65e?w=800",
                "category": "nature"
            },
            {
                "title": "Pont Dom Luis - Porto",
                "url": "https://images.unsplash.com/photo-1555881400-74d7acaacd8b?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "greece": {
        "name": "Grèce",
        "images": [
            {
                "title": "Acropole - Athènes",
                "url": "https://images.unsplash.com/photo-1555993539-1732b0258f3d?w=800",
                "category": "monument"
            },
            {
                "title": "Santorin - Oia",
                "url": "https://images.unsplash.com/photo-1533105079780-92b9be482077?w=800",
                "category": "architecture"
            },
            {
                "title": "Plage de Navagio - Zakynthos",
                "url": "https://images.unsplash.com/photo-1601581987809-a874a81309c9?w=800",
                "category": "nature"
            },
            {
                "title": "Monastères des Météores",
                "url": "https://images.unsplash.com/photo-1555993539-1732b0258f3d?w=800",
                "category": "monument"
            },
            {
                "title": "Mykonos",
                "url": "https://images.unsplash.com/photo-1573766064339-3723ef4d5735?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "netherlands": {
        "name": "Pays-Bas",
        "images": [
            {
                "title": "Canaux d'Amsterdam",
                "url": "https://images.unsplash.com/photo-1534351590666-13e3e96b5017?w=800",
                "category": "architecture"
            },
            {
                "title": "Moulins de Kinderdijk",
                "url": "https://images.unsplash.com/photo-1541855882-5dcb74f6d1ff?w=800",
                "category": "monument"
            },
            {
                "title": "Champs de tulipes",
                "url": "https://images.unsplash.com/photo-1518097085-a4ac9468e8b4?w=800",
                "category": "nature"
            },
            {
                "title": "Rijksmuseum - Amsterdam",
                "url": "https://images.unsplash.com/photo-1583251483534-53e5c809b0bf?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "japan": {
        "name": "Japon",
        "images": [
            {
                "title": "Mont Fuji",
                "url": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=800",
                "category": "nature"
            },
            {
                "title": "Temple Fushimi Inari - Kyoto",
                "url": "https://images.unsplash.com/photo-1545569341-9eb8b30979d9?w=800",
                "category": "monument"
            },
            {
                "title": "Tokyo - Shibuya",
                "url": "https://images.unsplash.com/photo-1542051841857-5f90071e7989?w=800",
                "category": "architecture"
            },
            {
                "title": "Cerisiers en fleurs",
                "url": "https://images.unsplash.com/photo-1522383225653-ed111181a951?w=800",
                "category": "nature"
            },
            {
                "title": "Temple Kinkaku-ji - Kyoto",
                "url": "https://images.unsplash.com/photo-1493976040374-85c8e12f0c0e?w=800",
                "category": "architecture"
            }
        ]
    },
    
    "usa": {
        "name": "États-Unis",
        "images": [
            {
                "title": "Statue de la Liberté - New York",
                "url": "https://images.unsplash.com/photo-1485738422979-f5c462d49f74?w=800",
                "category": "monument"
            },
            {
                "title": "Golden Gate Bridge - San Francisco",
                "url": "https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=800",
                "category": "architecture"
            },
            {
                "title": "Grand Canyon",
                "url": "https://images.unsplash.com/photo-1474044159687-1ee9f3a51722?w=800",
                "category": "nature"
            },
            {
                "title": "Times Square - New York",
                "url": "https://images.unsplash.com/photo-1496442226666-8d4d0e62e6e9?w=800",
                "category": "architecture"
            },
            {
                "title": "Yellowstone",
                "url": "https://images.unsplash.com/photo-1490806843957-31f4c9a91c65?w=800",
                "category": "nature"
            }
        ]
    }
}


def get_carousel_for_country(country: str) -> dict:
    """
    Retourne le carrousel d'images pour un pays donné.
    
    Args:
        country: Nom du pays (en français ou anglais)
    
    Returns:
        Dict avec name et liste d'images, ou None si pays non trouvé
    """
    country_normalized = country.lower().strip()
    
    # Mapping des noms français vers clés
    french_to_key = {
        "france": "france",
        "italie": "italy",
        "espagne": "spain",
        "allemagne": "germany",
        "royaume-uni": "united_kingdom",
        "angleterre": "united_kingdom",
        "portugal": "portugal",
        "grèce": "greece",
        "pays-bas": "netherlands",
        "japon": "japan",
        "états-unis": "usa",
        "etats-unis": "usa"
    }
    
    # Trouver la clé correspondante
    key = french_to_key.get(country_normalized)
    
    if not key:
        # Essayer directement avec le nom anglais
        key = country_normalized.replace(" ", "_")
    
    return COUNTRY_CAROUSELS.get(key)


def normalize_country_name(country: str) -> str:
    """
    Normalise le nom du pays pour le matching.
    
    Args:
        country: Nom du pays brut
    
    Returns:
        Nom normalisé (clé du dictionnaire)
    """
    country_lower = country.lower().strip()
    
    mappings = {
        "france": "france",
        "italie": "italy",
        "italy": "italy",
        "espagne": "spain",
        "spain": "spain",
        "allemagne": "germany",
        "germany": "germany",
        "royaume-uni": "united_kingdom",
        "united kingdom": "united_kingdom",
        "angleterre": "united_kingdom",
        "england": "united_kingdom",
        "portugal": "portugal",
        "grèce": "greece",
        "greece": "greece",
        "pays-bas": "netherlands",
        "netherlands": "netherlands",
        "japon": "japan",
        "japan": "japan",
        "états-unis": "usa",
        "etats-unis": "usa",
        "usa": "usa",
        "united states": "usa"
    }
    
    return mappings.get(country_lower, country_lower.replace(" ", "_"))
