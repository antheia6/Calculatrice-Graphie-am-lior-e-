import customtkinter as ctk
import tkinter as tk
from Graphique import Graphique
from clavier import Clavier
from calcul_fonctions import tracer_graphique
from tkinter import filedialog, messagebox
from fichier import saveCSV, chargeCSV
import os, subprocess

class Visuel(ctk.CTkFrame):
    def __init__(self,master):
        super().__init__(master)
        self.lignes = []
        self.entree_active = None

       
        self.mode_geo = False     
        self.points = []          
        self.selection = []       
        self.segments = []
        self.mode_vecteur = False
        self.vecteurs = []
        self.premier_point = None
        self.couleurs_vecteurs = [
            "tab:blue",
            "tab:purple",
            "tab:orange",
            "tab:cyan",
            "tab:pink"
]

        self.grid_columnconfigure(2, weight=1)
        self.grid_rowconfigure(1, weight=1)

        haut = ctk.CTkFrame(self)
        haut.grid(row = 0, column =0, columnspan =3, sticky = "ew")
        ctk.CTkButton(haut, text= "☰", width = 40, command = self.ouvrir_menu).pack(side = "left", padx =5, pady = 5)
        ctk.CTkLabel(haut, text="Calculatrice graphique", font=("Arial", 22)).pack(side="left", padx=10)
        verticale = ctk.CTkFrame(self, width = 50)
        verticale.grid(row =1, column =0, sticky= "ns")
        ctk.CTkButton(verticale, text="+", width=40, command = self.ajouter_ligne).pack(padx=5, pady=5)
        self.bouton_geo = ctk.CTkButton(verticale, text="△", width=40, command = self.mode_geometrie)
        self.bouton_geo.pack(padx=5, pady=5)
        ctk.CTkButton(verticale, text="Enter", width=40, command=self.afficher_fonctions).pack(padx=5, pady=5)
        self.couleur_bouton = self.bouton_geo.cget("fg_color")
        ctk.CTkButton(verticale, text="✖", width=40, command = self.effacer_geometrie).pack(padx=5, pady=5)
        self.bouton_vecteur = ctk.CTkButton(verticale, text="→", width=40, command=self.mode_vecteurs)
        self.bouton_vecteur.pack(padx=5, pady=5)
        panneau = ctk.CTkFrame(self, width = 300)
        panneau.grid(row=1, column=1, sticky="ns")
        self.parametre = {"a": 1.0, "b": 1.0, "c": 1.0}
        zone = ctk.CTkFrame(panneau)
        zone.pack(side="bottom", fill="x", padx=5, pady=5)
        for nom in ("a", "b", "c"):
            cadre = ctk.CTkFrame(zone)
            cadre.pack(fill="x", pady=2)
            ctk.CTkLabel(cadre, text=nom, width=20).pack(side="left")
            valeur = ctk.CTkLabel(cadre, text="1.0", width=40)
            valeur.pack(side="right")
            curseur = ctk.CTkSlider(cadre, from_=-10, to=10, number_of_steps=200,command=lambda v, n=nom, lab=valeur: self.changer_param(n, v, lab))
            curseur.set(1.0)
            curseur.pack(side="left", fill="x", expand=True, padx=5)
            repere = ctk.CTkFrame(curseur, width=2, height=14, fg_color="gray")
            repere.place(relx=0.55, rely=0.5, anchor="center")    
        self.liste = ctk.CTkScrollableFrame(panneau, width=280)
        self.liste.pack(fill="both", expand=True)

        self.graphique = Graphique(self)
        self.graphique.grid(row=1, column=2, sticky="nsew")
        self.graphique.on_clic = self.clic_graphique

        # clavier tout en bas, sous les trois colonnes
        self.clavier = Clavier(self, on_key=self.inserer)
        self.clavier.grid(row=2, column=0, columnspan=3, pady=(5, 0))

        self.ajouter_ligne()

    def ouvrir_menu(self):
        menu = tk.Menu(self, tearoff=0)
        menu.add_command(label="Enregistrer", command=self.enregistrer_csv)
        menu.add_command(label="Charger", command=self.charger_csv)
        menu.add_command(label="Accueil", command=self.master.show_menu)
        menu.add_command(label="Documentation", command=self.master.show_documentation)
        menu.tk_popup(self.winfo_pointerx(), self.winfo_pointery())


    def ajouter_ligne(self):
        cadre = ctk.CTkFrame(self.liste, fg_color="transparent")
        cadre.pack(fill="x", padx=5, pady=3)

        entree = ctk.CTkEntry(cadre, placeholder_text="ex : sin(x)")
        bouton = ctk.CTkButton(cadre, text="✕", width=28,
                            fg_color="#b00020", hover_color="#7a0016",
                            command=lambda c=cadre, e=entree: self.supprimer_ligne(c, e))
        bouton.pack(side="right", padx=(5, 0))
        entree.pack(side="left", fill="x", expand=True)

        entree.bind("<FocusIn>", lambda e, en=entree: setattr(self, "entree_active", en))
        self.lignes.append(entree)
        self.entree_active = entree

    def supprimer_ligne(self, cadre, entree):
        self.lignes.remove(entree)
        cadre.destroy()
        self.entree_active = self.lignes[-1] if self.lignes else None
        self.afficher_fonctions()

    def inserer(self, texte):
        if self.entree_active is None:
            return
        if texte == "⌫":
            pos = self.entree_active.index("insert")
            if pos > 0:
                self.entree_active.delete(pos - 1)
        else:
            self.entree_active.insert("insert", texte)

    def mode_geometrie(self):
        self.mode_geo = not self.mode_geo
        if self.mode_geo:
            self.bouton_geo.configure(fg_color="#2e7d32")   
        else:
            self.bouton_geo.configure(fg_color=self.couleur_bouton)
            self.selection = []
            self.redessiner_geometrie()

    def mode_vecteurs(self):
        self.mode_vecteur = not self.mode_vecteur
        self.premier_point = None
        if self.mode_vecteur:
            self.bouton_vecteur.configure(fg_color="#2e7d32")
        else:
            self.bouton_vecteur.configure(fg_color=self.couleur_bouton)

    def clic_graphique(self, x, y):
        if self.mode_vecteur:
            if self.premier_point is None:
                self.premier_point = (x, y)
            else:
                x1, y1 = self.premier_point
                dx = x - x1
                dy = y - y1

                couleur = self.couleurs_vecteurs[len(self.vecteurs) % len(self.couleurs_vecteurs)]

                vecteur = {"origine": (x1, y1),
                           "composantes": (dx, dy),
                           "couleur": couleur}
                self.vecteurs.append(vecteur)
                self.premier_point = None

                self.graphique.dessiner_vecteurs(self.vecteurs)

        if not self.mode_geo:
            self.graphique.marquer_survol()
            return
        k = self.graphique.indice_point_proche(self.points, x, y)
        if k is None:                      
            self.points.append((x, y))
            k = len(self.points) - 1

        if k in self.selection:            
            self.selection.remove(k)
        else:
            self.selection.append(k)

        if len(self.selection) == 2:       
            i, j = self.selection
            if (i, j) not in self.segments and (j, i) not in self.segments:
                self.segments.append((i, j))
            self.selection = []
        self.redessiner_geometrie()

    def redessiner_geometrie(self):
        self.graphique.dessiner_geometrie(self.points, self.selection, self.segments)

    def effacer_geometrie(self):
        self.points = []
        self.selection = []
        self.segments = []
        self.vecteurs = []
        self.premier_point = None
        self.redessiner_geometrie()
        self.graphique.effacer_marques()
        self.graphique.dessiner_vecteurs(self.vecteurs)

    def afficher_fonctions(self):
        fonctions = []

        for entree in self.lignes:
            fonction = entree.get().strip()

            if fonction:
                fonctions.append(fonction)

        resultats = tracer_graphique(fonctions, self.parametre) 

        self.graphique.effacer()

        for x, y in resultats:
            self.graphique.tracer(x, y)

        self.redessiner_geometrie()

    def enregistrer_csv(self):
        if not self.points:
          messagebox.showinfo("Enregistrer", "Aucune figure à enregistrer.")
          return
        chemin = filedialog.asksaveasfilename(
            title="Enregistrer la figure",
            defaultextension=".csv",
            initialdir=os.path.expanduser("~/Desktop"),
            initialfile="figure.csv",
            filetypes=[("CSV", "*.csv")])
        if not chemin:
            return
        try:
            saveCSV(chemin, self.points, self.segments)
        except Exception as err:
            messagebox.showerror("Enregistrer", f"Échec de l'enregistrement : {err}")
            return
        messagebox.showinfo("Enregistrer", f"Fichier enregistré :\n{chemin}")
        subprocess.run(["open", "-R", chemin])   

    def charger_csv(self):
        chemin = filedialog.askopenfilename(filetypes=[("CSV", "*.csv")])
        if not chemin:
            return
        try:
            points, segments = chargeCSV(chemin)
        except Exception as err:
            messagebox.showerror("Charger", f"Fichier illisible : {err}")
            return
        self.points = points
        self.segments = segments
        self.selection = []
        self.redessiner_geometrie()

    def changer_param(self, nom, valeur, label):
        self.parametre[nom] = round(valeur, 1)
        label.configure(text=f"{self.parametre[nom]: 1f}")
        self.afficher_fonctions()

    def norme_vecteur(self, vecteur):
        dx, dy = vecteur["composantes"]
        return math.hypot(dx, dy)

    def somme_vecteurs(self, u, v):
        dx = u["composantes"][0] + v["composantes"][0]
        dy = u["composantes"][1] + v["composantes"][1]
        return dx, dy

    def difference_vecteurs(self, u, v):
        dx = u["composantes"][0] - v["composantes"][0]
        dy = u["composantes"][1] - v["composantes"][1]
        return dx, dy

    def produit_scalaire(self, u, v):
        ux, uy = u["composantes"]
        vx, vy = v["composantes"]
        return ux * vx + uy * vy

    def angle_vecteurs(self, u, v):
        produit = self.produit_scalaire(u, v)
        norme_u = self.norme_vecteur(u)
        norme_v = self.norme_vecteur(v)

        if norme_u == 0 or norme_v == 0:
            return None

        cosinus = produit / (norme_u * norme_v)
        cosinus = max(-1, min(1, cosinus))

        return math.degrees(math.acos(cosinus))

    
    #fonction vecteurs qui me laisserait 
    #faire de formes en vecteurs avec des couleurs