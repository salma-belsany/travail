from typing import List, Dict, Any
from back_end.utils.choix import ChoixManager
from back_end.Projet import Projet


class ProjetSaisieManager:
    def __init__(self) -> None:
        self.cm = ChoixManager()

    def _afficher_options(self, options: List[str], prefix: str = "   ") -> None:
        """Affiche les options numérotées."""
        for i, option in enumerate(options, start=1):
            print(f"{prefix}{i:2d}. {option}")

    def unique(self, champ: str, valeur_actuelle: str = "") -> str:
        """Saisie d'un champ possédant des choix uniques."""
        label = self.cm.get_Mapping(champ)
        print(f"\n{'='*50}")
        print(f" {label} (actuel: {valeur_actuelle or 'aucun'})")

        options = self.cm.get_options(label)
        if not options:
            print(" Aucune option disponible.")
            return valeur_actuelle

        for i, opt in enumerate(options, start=1):
            marque = "✅" if opt == valeur_actuelle else "  "
            print(f"   {i}. {marque} {opt}")
        print("   0. Garder l'actuel")

        while True:
            saisie = input(f"👉 {label}: ").strip()
            if not saisie:
                print(f" Garde {valeur_actuelle}")
                return valeur_actuelle

            try:
                num = int(saisie) - 1
                if num == -1:
                    return valeur_actuelle
                if 0 <= num < len(options):
                    print(f" {options[num]}")
                    return options[num]
                print(f"❌ Entrez un nombre entre 0 et {len(options)}.")
            except ValueError:
                print("❌ Numéro uniquement.")

    def libre(self, champ: str, valeur_actuelle: str = "") -> str:
        """Saisie libre d'un champ textuel."""
        label = self.cm.get_Mapping(champ)
        saisie = input(f"{label} [actuel: '{valeur_actuelle}']: ").strip()
        return saisie if saisie else valeur_actuelle

    def liste(self, champ: str, valeur_actuelle: List[str] | None = None) -> List[str]:
        """Saisie de champs à choix multiples."""
        valeur_actuelle = valeur_actuelle or []
        label = self.cm.get_Mapping(champ)

        print(f"\n{'='*50}")
        print(f"📋 {label} (actuel: {', '.join(valeur_actuelle) or 'aucun'})")

        options = self.cm.get_options(label)
        if not options:
            print("❌ Aucune option disponible.")
            return valeur_actuelle

        print("   Options disponibles :")
        for i, opt in enumerate(options, start=1):
            marque = "✅ " if opt in valeur_actuelle else "   "
            print(f"   {i:2d}.{marque}{opt}")
       
        print("💡 Entrez des numéros séparés par des virgules (ex: 1,3) ou 'aucun'.")

        while True:
            saisie = input(f"👉 {label}: ").strip().lower()
            if saisie in {'aucun', '', 'garder'}:
                print(f"✅ Garde actuel: {', '.join(valeur_actuelle) or 'aucun'}")
                return valeur_actuelle

            try:
                nums = [int(x.strip()) - 1 for x in saisie.split(',')]
                choix = [options[n] for n in nums if 0 <= n < len(options)]
                if choix:
                    print(f"✅ {', '.join(choix)}")
                    return choix
                print("❌ Aucun choix valide.")
            except ValueError:
                print("❌ Format invalide. Exemple : 1,3,5")

    def saisir_champs(self, projet: Projet, type_action: str = "ajout") -> Dict[str, Any]:
        resultats: Dict[str, Any] = {}

        print(f"\n{'='*60}")
        print(f" {type_action.upper()} - SAISIE DES CHAMPS")
        print("="*60)

        """ SAISIE LIBRE """
        for champ in Projet.CHAMPS_TEXTE:
            actuel = getattr(projet, champ, "")
            nouveau = self.libre(champ, actuel)
            if nouveau != actuel:
                setattr(projet, champ, nouveau)
                resultats[champ] = nouveau
               
        """ CHOIX UNIQUES """
        for champ in Projet.CHAMPS_UNIQUES:
            actuel = getattr(projet, champ, "")
            nouveau = self.unique(champ, actuel)
            if nouveau != actuel:
                setattr(projet, champ, nouveau)
                resultats[champ] = nouveau

        """ CHOIX MULTIPLES  """
        for champ in Projet.CHAMPS_LISTES:
            actuel = getattr(projet, champ, [])
            nouveau = self.liste(champ, actuel)
            if nouveau != actuel:
                setattr(projet, champ, nouveau)
                resultats[champ] = nouveau

        print(f"\n🔍 {len(resultats)} champ(s) modifié(s): {', '.join(resultats.keys())}")
        return resultats

