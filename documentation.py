import customtkinter as ctk

TEXTE = """\
TRACER UNE FONCTION
• Cliquez dans un champ et écrivez une fonction, par exemple x² ou sin(x).
• Utilisez les touches de l'écran (123, ABC, f(x)) ou votre clavier.
• Cliquez sur «Enter» pour tracer. Le bouton « + » ajoute un champ pour une autre fonction.
• La multiplication peut s'écrire sans symbole : 2x, ax² + bx + c.

LES CURSEURS a, b ET c
• Écrivez par exemple ax² + bx + c.
• Bougez les curseurs sous la liste : la courbe se met à jour en direct.
• Les valeurs vont de -10 à 10, par pas de 0,1.

LIRE UNE VALEUR SUR LA COURBE
• Passez la souris près de la courbe : un point noir affiche x et y.
• Cliquez pour marquer ce point en rouge. Un second clic au même endroit le retire.

FIGURES GÉOMÉTRIQUES
• Le bouton △ active le mode géométrie : cliquez dans le graphique pour placer des points.
• Cliquez sur deux points pour tracer un segment, sa longueur s'affiche.
• Le bouton ✖ efface les points, les segments et les points marquéssur la courbe.

ENREGISTRER ET CHARGER
• Le menu ☰ propose « Enregistrer » et « Charger ».
• La figure (points et segments) est enregistrée dans un fichier CSV que vous
  retrouvez dans le Finder, puis rechargée plus tard.

ZOOM ET DÉPLACEMENT
• La barre sous le graphique permet de zoomer et de déplacer la fenêtre.
"""


class Documentation(ctk.CTkFrame):
    def __init__(self, master, on_retour):
        super().__init__(master)
        self.grid_columnconfigure(0, weight=1)
        self.grid_rowconfigure(1, weight=1)

        haut = ctk.CTkFrame(self)
        haut.grid(row=0, column=0, sticky="ew")
        ctk.CTkButton(haut, text="← Accueil", width=100,
                      command=on_retour).pack(side="left", padx=5, pady=5)
        ctk.CTkLabel(haut, text="Documentation",
                     font=("Arial", 22)).pack(side="left", padx=10)

        zone = ctk.CTkTextbox(self, wrap="word", font=("Arial", 16))
        zone.grid(row=1, column=0, sticky="nsew", padx=20, pady=20)
        zone.insert("1.0", TEXTE)
        zone.configure(state="disabled")