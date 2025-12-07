"""
🌍 SYSTÈME DE CARROUSEL D'IMAGES PAR PAYS
==========================================

Pour les villes hors top 50, ce système fournit un carrousel d'images
pertinentes basées sur le pays, pré-sélectionnées et cachées sur Cloudinary.

Chaque pays possède 5-8 images représentatives (monuments, paysages, culture).

Images uploadées sur Cloudinary pour performance optimale.
"""

# Images par pays (URLs Cloudinary - optimisées et mises en cache)
COUNTRY_CAROUSELS = {
    "france": {
        "name": "France",
        "images": [
            {
                "title": "Tour Eiffel - Paris",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145413/country_carousels/country_carousels/france/01_monument_tour_eiffel___paris.jpg",
                "category": "monument"
            },
            {
                "title": "Château de Chambord - Loire",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145414/country_carousels/country_carousels/france/02_architecture_ch%C3%A2teau_de_chambord___loire.jpg",
                "category": "architecture"
            },
            {
                "title": "Lavande en Provence",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145415/country_carousels/country_carousels/france/03_nature_lavande_en_provence.jpg",
                "category": "nature"
            },
            {
                "title": "Côte d'Azur - Nice",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145417/country_carousels/country_carousels/france/05_nature_c%C3%B4te_dazur___nice.jpg",
                "category": "nature"
            },
            {
                "title": "Versailles",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145419/country_carousels/country_carousels/france/06_architecture_versailles.jpg",
                "category": "architecture"
            }
        ]
    },
    
    "italy": {
        "name": "Italie",
        "images": [
            {
                "title": "Colisée - Rome",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145421/country_carousels/country_carousels/italy/01_monument_colis%C3%A9e___rome.jpg",
                "category": "monument"
            },
            {
                "title": "Canaux de Venise",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145422/country_carousels/country_carousels/italy/02_architecture_canaux_de_venise.jpg",
                "category": "architecture"
            },
            {
                "title": "Duomo di Milano",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145423/country_carousels/country_carousels/italy/04_architecture_duomo_di_milano.jpg",
                "category": "architecture"
            },
            {
                "title": "Toscane - Collines",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145424/country_carousels/country_carousels/italy/05_nature_toscane___collines.jpg",
                "category": "nature"
            },
            {
                "title": "Vatican - Basilique",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145425/country_carousels/country_carousels/italy/06_monument_vatican___basilique.jpg",
                "category": "monument"
            }
        ]
    },
    
    "spain": {
        "name": "Espagne",
        "images": [
            {
                "title": "Sagrada Familia - Barcelona",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145427/country_carousels/country_carousels/spain/01_architecture_sagrada_familia___barcelona.jpg",
                "category": "architecture"
            },
            {
                "title": "Alhambra - Granada",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145428/country_carousels/country_carousels/spain/02_monument_alhambra___granada.jpg",
                "category": "monument"
            },
            {
                "title": "Plaza de España - Sevilla",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145429/country_carousels/country_carousels/spain/03_architecture_plaza_de_espa%C3%B1a___sevilla.jpg",
                "category": "architecture"
            },
            {
                "title": "Park Güell - Barcelona",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145430/country_carousels/country_carousels/spain/04_nature_park_g%C3%BCell___barcelona.jpg",
                "category": "nature"
            },
            {
                "title": "Palacio Real - Madrid",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145430/country_carousels/country_carousels/spain/05_monument_palacio_real___madrid.jpg",
                "category": "monument"
            }
        ]
    },
    
    "germany": {
        "name": "Allemagne",
        "images": [
            {
                "title": "Porte de Brandebourg - Berlin",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145432/country_carousels/country_carousels/germany/01_monument_porte_de_brandebourg___berlin.jpg",
                "category": "monument"
            },
            {
                "title": "Château de Neuschwanstein",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145433/country_carousels/country_carousels/germany/02_architecture_ch%C3%A2teau_de_neuschwanstein.jpg",
                "category": "architecture"
            },
            {
                "title": "Reichstag - Berlin",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145434/country_carousels/country_carousels/germany/03_architecture_reichstag___berlin.jpg",
                "category": "architecture"
            },
            {
                "title": "Marienplatz - Munich",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145435/country_carousels/country_carousels/germany/04_monument_marienplatz___munich.jpg",
                "category": "monument"
            },
            {
                "title": "Forêt Noire",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145437/country_carousels/country_carousels/germany/05_nature_for%C3%AAt_noire.jpg",
                "category": "nature"
            }
        ]
    },
    
    "united_kingdom": {
        "name": "Royaume-Uni",
        "images": [
            {
                "title": "Big Ben - Londres",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145438/country_carousels/country_carousels/united_kingdom/01_monument_big_ben___londres.jpg",
                "category": "monument"
            },
            {
                "title": "Tower Bridge - Londres",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145439/country_carousels/country_carousels/united_kingdom/02_architecture_tower_bridge___londres.jpg",
                "category": "architecture"
            },
            {
                "title": "Buckingham Palace",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145441/country_carousels/country_carousels/united_kingdom/05_architecture_buckingham_palace.jpg",
                "category": "architecture"
            }
        ]
    },
    
    "portugal": {
        "name": "Portugal",
        "images": [
            {
                "title": "Tour de Belém - Lisbonne",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145442/country_carousels/country_carousels/portugal/01_monument_tour_de_bel%C3%A9m___lisbonne.jpg",
                "category": "monument"
            },
            {
                "title": "Palais de Pena - Sintra",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145443/country_carousels/country_carousels/portugal/03_architecture_palais_de_pena___sintra.jpg",
                "category": "architecture"
            },
            {
                "title": "Pont Dom Luis - Porto",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145445/country_carousels/country_carousels/portugal/05_architecture_pont_dom_luis___porto.jpg",
                "category": "architecture"
            }
        ]
    },
    
    "greece": {
        "name": "Grèce",
        "images": [
            {
                "title": "Santorin - Oia",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145447/country_carousels/country_carousels/greece/02_architecture_santorin___oia.jpg",
                "category": "architecture"
            },
            {
                "title": "Plage de Navagio - Zakynthos",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145448/country_carousels/country_carousels/greece/03_nature_plage_de_navagio___zakynthos.jpg",
                "category": "nature"
            }
        ]
    },
    
    "netherlands": {
        "name": "Pays-Bas",
        "images": [
            {
                "title": "Canaux d'Amsterdam",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145450/country_carousels/country_carousels/netherlands/01_architecture_canaux_damsterdam.jpg",
                "category": "architecture"
            }
        ]
    },
    
    "japan": {
        "name": "Japon",
        "images": [
            {
                "title": "Mont Fuji",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145454/country_carousels/country_carousels/japan/01_nature_mont_fuji.jpg",
                "category": "nature"
            },
            {
                "title": "Temple Fushimi Inari - Kyoto",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145454/country_carousels/country_carousels/japan/02_monument_temple_fushimi_inari___kyoto.jpg",
                "category": "monument"
            },
            {
                "title": "Tokyo - Shibuya",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145455/country_carousels/country_carousels/japan/03_architecture_tokyo___shibuya.jpg",
                "category": "architecture"
            },
            {
                "title": "Cerisiers en fleurs",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145457/country_carousels/country_carousels/japan/04_nature_cerisiers_en_fleurs.jpg",
                "category": "nature"
            },
            {
                "title": "Temple Kinkaku-ji - Kyoto",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145458/country_carousels/country_carousels/japan/05_architecture_temple_kinkaku_ji___kyoto.jpg",
                "category": "architecture"
            }
        ]
    },
    
    "usa": {
        "name": "États-Unis",
        "images": [
            {
                "title": "Statue de la Liberté - New York",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145459/country_carousels/country_carousels/usa/01_monument_statue_de_la_libert%C3%A9___new_york.jpg",
                "category": "monument"
            },
            {
                "title": "Golden Gate Bridge - San Francisco",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145460/country_carousels/country_carousels/usa/02_architecture_golden_gate_bridge___san_francisco.jpg",
                "category": "architecture"
            },
            {
                "title": "Grand Canyon",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145461/country_carousels/country_carousels/usa/03_nature_grand_canyon.jpg",
                "category": "nature"
            },
            {
                "title": "Times Square - New York",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145463/country_carousels/country_carousels/usa/04_architecture_times_square___new_york.jpg",
                "category": "architecture"
            },
            {
                "title": "Yellowstone",
                "url": "https://res.cloudinary.com/dtzdckq9h/image/upload/v1765145464/country_carousels/country_carousels/usa/05_nature_yellowstone.jpg",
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
