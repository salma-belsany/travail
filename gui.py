import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox, ttk

from back_end.Projet import Projet
from back_end.Utilisateur import Utilisateur
from back_end.utils.choix import ChoixManager


class ProjetManagerApp:
    DATA_PATH = Path("data/projets.json")

    FIELD_LABELS = {
        "nom": "Nom du projet",
        "collaborateur_referent": "Collaborateur",
        "directory": "Directory",
        "Mots_cles": "Mots clés",
        "date_debut": "Date début",
        "date_fin": "Date fin",
        "client": "Client",
        "type_etude": "Type d'études",
        "type_donnees_entrees": "Type de données d'entrées",
        "type_calculs": "Type de calculs",
        "logiciels_utilises": "Logiciels",
        "livrable": "Livrables",
        "statut": "Statut",
        "type_activites": "Type d'activités",
        "type_contrat": "Type de contrat",
        "commentaire": "Commentaire"
    }

    CHOICES = {
        "client": "Clients",
        "statut": "Statut",
        "type_activites": "Type d'activitées",
        "type_contrat": "Type de contrat",
        "type_etude": "Type d'études",
        "type_donnees_entrees": "Type de données d'entrées",
        "type_calculs": "Type de calculs",
        "logiciels_utilises": "Logiciels",
        "livrable": "Livrables"
    }

    SINGLE_TEXT_FIELDS = [
        "nom",
        "collaborateur_referent",
        "directory",
        "Mots_cles",
        "date_debut",
        "date_fin"
    ]

    UNIQUE_FIELDS = ["client", "statut", "type_activites", "type_contrat"]
    LIST_FIELDS = ["type_etude", "type_donnees_entrees", "type_calculs", "logiciels_utilises", "livrable"]

    def __init__(self):
        self.utilisateur = Utilisateur()
        self.choix = ChoixManager()
        self.projets = []
        self.selected_project_id = None
        self.file_path = self.DATA_PATH
        self.root = tk.Tk()
        self.root.title("Gestion Projets - Interface Tkinter")
        self.root.geometry("1280x760")
        self.root.minsize(1100, 650)
        self._build_ui()
        self._load_data()

    def run(self):
        self.root.mainloop()

    def _load_data(self):
        self.file_path.parent.mkdir(parents=True, exist_ok=True)
        if self.file_path.exists():
            try:
                with open(self.file_path, "r", encoding="utf-8") as f:
                    self.projets = json.load(f)
            except Exception:
                messagebox.showwarning("Chargement", "Le fichier JSON est corrompu. Un nouveau fichier sera créé.")
                self.projets = []
        else:
            self.projets = []
        self._refresh_tree()

    def _save_data(self):
        with open(self.file_path, "w", encoding="utf-8") as f:
            json.dump(self.projets, f, indent=2, ensure_ascii=False)

    def _build_ui(self):
        toolbar = ttk.Frame(self.root, padding=(10, 10))
        toolbar.pack(fill="x")

        ttk.Label(toolbar, text="Gestionnaire de projets", font=("Segoe UI", 16, "bold")).pack(side="left")
        ttk.Button(toolbar, text="Ouvrir fichier", command=self._choose_file).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Nouveau projet", command=self._clear_form).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Supprimer", command=self._delete_project).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Dupliquer", command=self._duplicate_project).pack(side="right", padx=4)
        ttk.Button(toolbar, text="Enregistrer", command=self._save_project).pack(side="right", padx=4)

        notebook = ttk.Notebook(self.root)
        notebook.pack(fill="both", expand=True, padx=10, pady=10)

        self._build_tree_tab(notebook)
        self._build_form_tab(notebook)

    def _build_tree_tab(self, notebook):
        frame = ttk.Frame(notebook)
        notebook.add(frame, text="Projets")

        columns = ["nom", "client", "type_etude", "type_contrat", "type_activites", "statut", "date_debut", "date_fin"]
        self.tree = ttk.Treeview(frame, columns=columns, show="headings", selectmode="browse")
        self.tree.bind("<<TreeviewSelect>>", self._on_tree_select)

        headings = {
            "nom": "Nom du projet",
            "client": "Client",
            "type_etude": "Type d'études",
            "type_contrat": "Type de contrat",
            "type_activites": "Type d'activités",
            "statut": "Statut",
            "date_debut": "Date début",
            "date_fin": "Date fin"
        }
        for key in columns:
            self.tree.heading(key, text=headings[key])
            self.tree.column(key, width=140, anchor="w")

        vsb = ttk.Scrollbar(frame, orient="vertical", command=self.tree.yview)
        self.tree.configure(yscrollcommand=vsb.set)
        self.tree.pack(side="left", fill="both", expand=True)
        vsb.pack(side="left", fill="y")

        details = ttk.Frame(frame, padding=(10, 10))
        details.pack(side="right", fill="y")
        ttk.Label(details, text="Sélectionnez un projet pour afficher les détails", wraplength=260).pack()

    def _build_form_tab(self, notebook):
        form_frame = ttk.Frame(notebook)
        notebook.add(form_frame, text="Formulaire")

        left = ttk.Labelframe(form_frame, text="Informations générales", padding=10)
        left.grid(row=0, column=0, sticky="nsew", padx=(0, 8), pady=8)

        middle = ttk.Labelframe(form_frame, text="Caractéristiques techniques", padding=10)
        middle.grid(row=0, column=1, sticky="nsew", padx=8, pady=8)

        right = ttk.Labelframe(form_frame, text="Statut et contrat", padding=10)
        right.grid(row=0, column=2, sticky="nsew", padx=(8, 0), pady=8)

        form_frame.columnconfigure(0, weight=1)
        form_frame.columnconfigure(1, weight=1)
        form_frame.columnconfigure(2, weight=1)

        self.inputs = {}
        self.listboxes = {}

        for field in self.SINGLE_TEXT_FIELDS:
            self._create_label_entry(left, field)

        self._create_label_text(right, "commentaire")

        for field in ["client", "statut", "type_activites", "type_contrat"]:
            self._create_label_combobox(right, field)

        self._create_label_combobox(middle, "type_etude")
        self._create_label_combobox(middle, "type_donnees_entrees")
        self._create_listbox(middle, "type_calculs")
        self._create_listbox(middle, "logiciels_utilises")
        self._create_listbox(middle, "livrable")

    def _create_label_entry(self, parent, field_name):
        label = ttk.Label(parent, text=self.FIELD_LABELS[field_name])
        label.pack(anchor="w", pady=(8, 0))
        var = tk.StringVar()
        entry = ttk.Entry(parent, textvariable=var)
        entry.pack(fill="x", pady=4)
        self.inputs[field_name] = var

    def _create_label_combobox(self, parent, field_name):
        label = ttk.Label(parent, text=self.FIELD_LABELS[field_name])
        label.pack(anchor="w", pady=(8, 0))
        values = self.choix.options.get(self.CHOICES[field_name], [])
        var = tk.StringVar()
        combo = ttk.Combobox(parent, textvariable=var, values=values, state="readonly")
        combo.pack(fill="x", pady=4)
        self.inputs[field_name] = var

    def _create_label_text(self, parent, field_name):
        label = ttk.Label(parent, text=self.FIELD_LABELS[field_name])
        label.pack(anchor="w", pady=(8, 0))
        self.inputs[field_name] = tk.Text(parent, height=6, wrap="word")
        self.inputs[field_name].pack(fill="both", pady=4, expand=True)

    def _create_listbox(self, parent, field_name):
        label = ttk.Label(parent, text=self.FIELD_LABELS[field_name])
        label.pack(anchor="w", pady=(8, 0))
        frame = ttk.Frame(parent)
        frame.pack(fill="both", pady=4, expand=True)
        values = self.choix.options.get(self.CHOICES[field_name], [])
        listbox = tk.Listbox(frame, selectmode="multiple", height=6, exportselection=False)
        for value in values:
            listbox.insert("end", value)
        listbox.pack(side="left", fill="both", expand=True)
        scrollbar = ttk.Scrollbar(frame, orient="vertical", command=listbox.yview)
        listbox.configure(yscrollcommand=scrollbar.set)
        scrollbar.pack(side="right", fill="y")
        self.listboxes[field_name] = listbox

    def _choose_file(self):
        path = filedialog.askopenfilename(title="Ouvrir fichier JSON", filetypes=[("JSON", "*.json")])
        if path:
            self.file_path = Path(path)
            self._load_data()
            messagebox.showinfo("Fichier ouvert", f"Chargé : {self.file_path}")

    def _refresh_tree(self):
        for item in self.tree.get_children():
            self.tree.delete(item)
        for projet in self.projets:
            type_etude = projet.get("type_etude", "")
            if isinstance(type_etude, list):
                type_etude = ", ".join(type_etude)
            self.tree.insert(
                "",
                "end",
                iid=projet["id"],
                values=(
                    projet.get("nom", ""),
                    projet.get("client", ""),
                    type_etude,
                    projet.get("type_contrat", ""),
                    projet.get("type_activites", ""),
                    projet.get("statut", ""),
                    projet.get("date_debut", ""),
                    projet.get("date_fin", "")
                )
            )

    def _on_tree_select(self, event):
        selected = self.tree.selection()
        if not selected:
            return
        projet_id = selected[0]
        projet = next((p for p in self.projets if p["id"] == projet_id), None)
        if projet:
            self.selected_project_id = projet_id
            self._populate_form(projet)

    def _populate_form(self, projet):
        for field in self.SINGLE_TEXT_FIELDS + self.UNIQUE_FIELDS + ["type_etude", "type_donnees_entrees"]:
            self.inputs[field].set(projet.get(field, ""))
        self.inputs["commentaire"].delete("1.0", "end")
        self.inputs["commentaire"].insert("1.0", projet.get("commentaire", ""))

        for field, listbox in self.listboxes.items():
            listbox.selection_clear(0, "end")
            values = projet.get(field, []) or []
            for idx, item in enumerate(listbox.get(0, "end")):
                if item in values:
                    listbox.selection_set(idx)

    def _clear_form(self):
        self.selected_project_id = None
        for field in self.SINGLE_TEXT_FIELDS + self.UNIQUE_FIELDS + ["type_etude", "type_donnees_entrees"]:
            if field == "commentaire":
                continue
            self.inputs[field].set("")
        self.inputs["commentaire"].delete("1.0", "end")
        for listbox in self.listboxes.values():
            listbox.selection_clear(0, "end")
        self.tree.selection_remove(self.tree.selection())

    def _get_form_data(self):
        data = {}
        for field in self.SINGLE_TEXT_FIELDS + self.UNIQUE_FIELDS + ["type_etude", "type_donnees_entrees"]:
            value = self.inputs[field].get().strip()
            if field in ["type_etude", "type_donnees_entrees"]:
                data[field] = [value] if value else []
            else:
                data[field] = value
        data["commentaire"] = self.inputs["commentaire"].get("1.0", "end").strip()
        for field, listbox in self.listboxes.items():
            selection = [listbox.get(i) for i in listbox.curselection()]
            data[field] = selection
        return data

    def _save_project(self):
        projet_data = self._get_form_data()
        if not projet_data["nom"]:
            messagebox.showerror("Erreur", "Le champ Nom du projet est obligatoire.")
            return

        if self.selected_project_id:
            for i, existing in enumerate(self.projets):
                if existing["id"] == self.selected_project_id:
                    self.projets[i] = {**existing, **projet_data}
                    break
            messagebox.showinfo("Projet modifié", "Le projet a été mis à jour.")
        else:
            projet = Projet(self.utilisateur.id_utilisateur)
            projet.nom = projet_data["nom"]
            for key, value in projet_data.items():
                if key != "nom" and hasattr(projet, key):
                    setattr(projet, key, value)
            self.projets.append(projet.to_dict())
            self.selected_project_id = projet.id
            messagebox.showinfo("Projet créé", "Le projet a été créé et enregistré.")

        self._save_data()
        self._refresh_tree()
        self.tree.selection_set(self.selected_project_id)

    def _delete_project(self):
        if not self.selected_project_id:
            messagebox.showwarning("Sélection", "Sélectionnez d'abord un projet à supprimer.")
            return
        projet = next((p for p in self.projets if p["id"] == self.selected_project_id), None)
        if not projet:
            return
        if not messagebox.askyesno("Supprimer", f"Supprimer le projet '{projet.get('nom', '')}' ?"):
            return
        self.projets = [p for p in self.projets if p["id"] != self.selected_project_id]
        self._save_data()
        self._refresh_tree()
        self._clear_form()
        messagebox.showinfo("Supprimé", "Le projet a été supprimé.")

    def _duplicate_project(self):
        if not self.selected_project_id:
            messagebox.showwarning("Sélection", "Sélectionnez un projet à dupliquer.")
            return
        original = next((p for p in self.projets if p["id"] == self.selected_project_id), None)
        if not original:
            return
        copie = {**original}
        copie["id"] = Projet(self.utilisateur.id_utilisateur).id
        copie["nom"] = f"{original.get('nom', '')} (copie)"
        self.projets.append(copie)
        self._save_data()
        self._refresh_tree()
        self.tree.selection_set(copie["id"])
        messagebox.showinfo("Dupliqué", f"Le projet '{copie['nom']}' a été dupliqué.")
