import json
import uuid
import os
from datetime import datetime
from typing import Dict, List, Any, Optional

from back_end.Utilisateur import Utilisateur
from back_end.Projet import Projet
from back_end.utils.ProjetSaisieManager import ProjetSaisieManager


class GestionnaireProjets:    
    def __init__(self):
        self.utilisateur = Utilisateur()
        self.chemin_projets = self._saisir_chemin_json()
        self.projets = self._charger_projets()
        self.saisie = ProjetSaisieManager()
   
    def _saisir_chemin_json(self) -> str:
        print("\n=== CONFIGURATION PROJETS.JSON ===")
        while True:
            chemin = input("Chemin (ex: //serveur/projets.json): ").strip()
            if os.path.exists(chemin) and chemin.lower().endswith('.json'):
                print(f"✅ Fichier trouvé: {chemin}")
                return chemin
            print("❌ Fichier inexistant ou pas .json")
   
    def _charger_projets(self) -> List[Dict]:
        """Charge les projets depuis JSON avec fallback."""
        if os.path.exists(self.chemin_projets):
            try:
                with open(self.chemin_projets, 'r', encoding='utf-8') as f:
                    projets = json.load(f)
                    print(f"✅ {len(projets)} projets chargés")
                    return projets
            except:
                print(" JSON corrompu → nouvelle liste")
        os.makedirs("data", exist_ok=True)
        print("data/ créé")
        return []
   
    def _sauvegarder_projets(self) -> None:
        """Sauvegarde persistante avec formatage JSON."""
        with open(self.chemin_projets, 'w', encoding='utf-8') as f:
            json.dump(self.projets, f, indent=2, ensure_ascii=False)
   
    def ajouter_projet(self) -> Optional[Dict]:
        """Ajout interactif complet."""
        nom = input(" Nom: ").strip()
        if not nom: return None
       
        projet = Projet(self.utilisateur.id_utilisateur)
        projet.nom = nom
        self.saisie.saisir_champs(projet, "ajout")
       
        self.projets.append(projet.to_dict())
        self._sauvegarder_projets()
        print(f"✅ Projet '{projet.nom}' créé!")
        return projet.to_dict()
   
    def lister_projets(self) -> None:
        """Affichage structuré des projets."""
        if not self.projets:
            print("❌ Aucun projet")
            return
       
        print(f"\n {len(self.projets)} projet(s):")
        print("=" * 80)
        for i, p in enumerate(self.projets, 1):
            print(f"\n{i}. {p.get('nom', 'Sans nom')}")
            for champ in Projet.CHAMPS_UTILISATEUR:
                val = p.get(champ)
                if val:
                    affichage = ', '.join(map(str, val)) if isinstance(val, list) else str(val)
                    print(f"   {champ.replace('_', ' ').title()}: {affichage}")
            print("-" * 80)
   
    def modifier_projet(self, projet_id: str) -> Optional[Dict]:
        """Modification interactive avec gestion nom."""
        projet_data = next((p for p in self.projets if p['id'] == projet_id), None)
        if not projet_data or projet_data.get('id_utilisateur') != self.utilisateur.id_utilisateur:
            print("❌ Projet introuvable")
            return None
       
        # Reconstruction avec getattr pour sécurité
        projet = Projet(self.utilisateur.id_utilisateur)
        for k, v in projet_data.items():
            if k not in ['id', 'id_utilisateur'] and hasattr(projet, k):
                setattr(projet, k, v)
       
        nom_actuel = getattr(projet, 'nom', projet_data.get('nom', 'Sans nom'))
        print(f"\n Modification du projet: '{nom_actuel}'")

        nouveau_nom = input(f" Nouveau nom de [{nom_actuel}]: ").strip()
        if nouveau_nom:
            setattr(projet, 'nom', nouveau_nom)
            nom_actuel = nouveau_nom  
       
        modifications = self.saisie.saisir_champs(projet, "modification")
       
        if modifications or getattr(projet, 'nom', '') != projet_data.get('nom', ''):
            self.projets = [p if p['id'] != projet_id else projet.to_dict() for p in self.projets]
            self._sauvegarder_projets()
            total = len(modifications) + (getattr(projet, 'nom', '') != projet_data.get('nom', ''))
            print(f"✅  Le projet '{projet.nom}' est bien modifié ")
            return projet.to_dict()
        print("❌ Aucun changement")
        return None

   
    def dupliquer_projet(self, projet_id: str, nouveau_nom: str = None) -> Optional[Dict]:
        orig = next((p for p in self.projets if p['id'] == projet_id), None)
        if not orig: return None
       
        copie = {
            **orig,
            "id": str(uuid.uuid4()),
            "id_utilisateur": self.utilisateur.id_utilisateur,
            "date_creation": datetime.now().strftime("%Y-%m-%d"),
            "nom": nouveau_nom or f"{orig['nom']} (copie)"
        }
        self.projets.append(copie)
        self._sauvegarder_projets()
        print(f"✅ '{copie['nom']}' dupliqué")
        return copie
   
    def supprimer_projet(self, projet_id: str) -> bool:
        projet = next((p for p in self.projets if p['id'] == projet_id), None)
        if not projet or projet.get('id_utilisateur') != self.utilisateur.id_utilisateur:
            print("❌ Projet introuvable")
            return False
       
        if input(f" Supprimer '{projet['nom']}' ? (o/n): ").lower() != 'o':
            return False
       
        self.projets = [p for p in self.projets if p['id'] != projet_id]
        self._sauvegarder_projets()
        print("✅ Supprimé")
        return True

