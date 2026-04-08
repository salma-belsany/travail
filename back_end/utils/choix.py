import json
import os

class ChoixManager:
    MAPPING = {
            "client": "Clients",
            "type etude": "Type d'études",
            "type d'etude": "Type d'études",
            "type contrat": "Type de contrat",
            "type donnees entrees": "Type de données d'entrées",
            "type calculs": "Type de calculs",
            "logiciels": "Logiciels",
            "logiciels utilise": "Logiciels",
            "logiciels utilises": "Logiciels",
            "type activites": "Type d'activitées",
            "statut": "Statut",
            "livrable": "Livrables"
    }
    def __init__(self):
        chemins = ["choix.json", "back_end/choix.json", "./back_end/choix.json"]
        self.options = {}
       
        for chemin in chemins:
            if os.path.exists(chemin):
                try:
                    with open(chemin, 'r', encoding='utf-8') as f:
                        self.options = json.load(f)                        
                        return
                except:
                    continue
       
        print("❌ choix.json NON trouvé nulle part")

    def get_Mapping(self, champ: str) -> str:
        return self.MAPPING.get(champ, champ.replace('_', ' ').title())
   
    def get_options(self, categorie):            
        # Recherche exacte (insensible casse)
        categorie_lower = categorie.lower()
        for label, cle_json in self.MAPPING.items():
            if label in categorie_lower:
                return self.options.get(cle_json, [])
       
        # DEBUG complet
        print(f"[DEBUG] Clés JSON: {list(self.options.keys())}")
        print("[DEBUG] ❌ RIEN trouvé")
        return []