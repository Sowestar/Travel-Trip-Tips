"""
📸 HARDCODED IMAGES - Solution finale et fiable
================================================

ABANDONNE Unsplash complètement.
Utilise des images Unsplash HARDCODÉES par type d'activité.
Simple, rapide, fiable, ZÉRO API call.
"""

class HardcodedImageProvider:
    """Bibliothèque d'images HARDCODÉES par type d'activité"""
    
    # Images par MOT-CLÉ (soigneusement sélectionnées sur Unsplash)
    IMAGES = {
        # MUSÉES
        'museum': [
            'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80',  # Museum interior
            'https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=800&q=80',  # Art gallery
            'https://images.unsplash.com/photo-1582555172866-f73bb12a2ab3?w=800&q=80',  # Museum hall
        ],
        'musée': [
            'https://images.unsplash.com/photo-1554907984-15263bfd63bd?w=800&q=80',
            'https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=800&q=80',
            'https://images.unsplash.com/photo-1582555172866-f73bb12a2ab3?w=800&q=80',
        ],
        'städel': [
            'https://images.unsplash.com/photo-1564399579883-451a5d44ec08?w=800&q=80',  # Art museum
        ],
        
        # ZOO & ANIMAUX
        'zoo': [
            'https://images.unsplash.com/photo-1564349683136-77e08dba1ef7?w=800&q=80',  # Elephant
            'https://images.unsplash.com/photo-1437622368342-7a3d73a34c8f?w=800&q=80',  # Giraffe
            'https://images.unsplash.com/photo-1563089145-599997674d42?w=800&q=80',  # Lion
        ],
        
        # BATEAUX & RIVIÈRES
        'bateau': [
            'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',  # Boat on river
            'https://images.unsplash.com/photo-1569144654912-5f146d08b98b?w=800&q=80',  # River cruise
        ],
        'boat': [
            'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',
        ],
        'rivière': [
            'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',
        ],
        'river': [
            'https://images.unsplash.com/photo-1544551763-46a013bb70d5?w=800&q=80',
        ],
        
        # MAISONS HISTORIQUES
        'maison': [
            'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800&q=80',  # Historic house
            'https://images.unsplash.com/photo-1523217582562-09d0def993a6?w=800&q=80',  # Old building
        ],
        'goethe': [
            'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800&q=80',  # Historic house
        ],
        'house': [
            'https://images.unsplash.com/photo-1564013799919-ab600027ffc6?w=800&q=80',
        ],
        
        # PARCS & JARDINS
        'parc': [
            'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',  # Park path
            'https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=800&q=80',  # Garden
            'https://images.unsplash.com/photo-1501594907352-04cda38ebc29?w=800&q=80',  # Nature
        ],
        'park': [
            'https://images.unsplash.com/photo-1441974231531-c6227db76b6e?w=800&q=80',
        ],
        'jardin': [
            'https://images.unsplash.com/photo-1585320806297-9794b3e4eeae?w=800&q=80',  # Garden
        ],
        'garden': [
            'https://images.unsplash.com/photo-1585320806297-9794b3e4eeae?w=800&q=80',
        ],
        'grüneburg': [
            'https://images.unsplash.com/photo-1542273917363-3b1817f69a2d?w=800&q=80',  # Park
        ],
        'palmengarten': [
            'https://images.unsplash.com/photo-1585320806297-9794b3e4eeae?w=800&q=80',  # Botanical
        ],
        
        # MARCHÉS & NOURRITURE
        'marché': [
            'https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=800&q=80',  # Market stall
            'https://images.unsplash.com/photo-1555939594-58d7cb561ad1?w=800&q=80',  # Food market
        ],
        'market': [
            'https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=800&q=80',
        ],
        'kleinmarkthalle': [
            'https://images.unsplash.com/photo-1488459716781-31db52582fe9?w=800&q=80',  # Market
        ],
        
        # RESTAURANTS & CAFÉS
        'restaurant': [
            'https://images.unsplash.com/photo-1517248135467-4c7edcad34c4?w=800&q=80',  # Restaurant interior
            'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800&q=80',  # Dining
            'https://images.unsplash.com/photo-1555396273-367ea4eb4db5?w=800&q=80',  # Restaurant
        ],
        'café': [
            'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=800&q=80',  # Cafe
        ],
        'cafe': [
            'https://images.unsplash.com/photo-1554118811-1e0d58224f24?w=800&q=80',
        ],
        'dîner': [
            'https://images.unsplash.com/photo-1414235077428-338989a2e8c0?w=800&q=80',  # Dinner
        ],
        'dégustation': [
            'https://images.unsplash.com/photo-1510812431401-41d2bd2722f3?w=800&q=80',  # Wine tasting
        ],
        
        # CATHÉDRALES & ÉGLISES
        'cathédrale': [
            'https://images.unsplash.com/photo-1519677100203-a0e668c92439?w=800&q=80',  # Cathedral
        ],
        'cathedral': [
            'https://images.unsplash.com/photo-1519677100203-a0e668c92439?w=800&q=80',
        ],
        'église': [
            'https://images.unsplash.com/photo-1548625149-fc4a29cf7092?w=800&q=80',  # Church
        ],
        'church': [
            'https://images.unsplash.com/photo-1548625149-fc4a29cf7092?w=800&q=80',
        ],
        
        # OPÉRA & THÉÂTRES
        'opéra': [
            'https://images.unsplash.com/photo-1503095396549-807759245b35?w=800&q=80',  # Opera house
            'https://images.unsplash.com/photo-1580809361436-42a7ec204889?w=800&q=80',  # Theater
        ],
        'opera': [
            'https://images.unsplash.com/photo-1503095396549-807759245b35?w=800&q=80',
        ],
        'théâtre': [
            'https://images.unsplash.com/photo-1580809361436-42a7ec204889?w=800&q=80',
        ],
        'theater': [
            'https://images.unsplash.com/photo-1580809361436-42a7ec204889?w=800&q=80',
        ],
        
        # VIEILLE VILLE & ARCHITECTURE
        'vieille ville': [
            'https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=800&q=80',  # Old town
            'https://images.unsplash.com/photo-1515542622106-78bda8ba0e5b?w=800&q=80',  # Historic street
        ],
        'old town': [
            'https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=800&q=80',
        ],
        'römerberg': [
            'https://images.unsplash.com/photo-1467269204594-9661b134dd2b?w=800&q=80',  # Medieval
        ],
        'architecture': [
            'https://images.unsplash.com/photo-1511818966892-d7d671e672a2?w=800&q=80',  # Building
        ],
        
        # DEFAULT
        'default': [
            'https://images.unsplash.com/photo-1488646953014-85cb44e25828?w=800&q=80',  # Travel
            'https://images.unsplash.com/photo-1506905925346-21bda4d32df4?w=800&q=80',  # Compass
            'https://images.unsplash.com/photo-1469854523086-cc02fe5d8800?w=800&q=80',  # Camera
        ]
    }
    
    @classmethod
    def get_image(cls, activity_title: str, diversity_index: int = 0) -> str:
        """
        Retourne une image HARDCODÉE basée sur le titre
        
        Args:
            activity_title: "Visite au Zoo de Francfort"
            diversity_index: Index pour diversité
        
        Returns:
            URL de l'image
        """
        title_lower = activity_title.lower()
        
        # Chercher le premier mot-clé trouvé dans le titre
        for keyword, images in cls.IMAGES.items():
            if keyword in title_lower:
                # Sélectionner une image basée sur diversity_index
                selected = images[diversity_index % len(images)]
                return f"{selected}&v={diversity_index}"
        
        # Si aucun mot-clé trouvé, utiliser default
        default_images = cls.IMAGES['default']
        return f"{default_images[diversity_index % len(default_images)]}&v={diversity_index}"
