import os
import customtkinter as ctk
from PIL import Image
import textwrap

DOSSIER = os.path.dirname(os.path.abspath(__file__))
LOGO = os.path.join(DOSSIER, "images", "logo.png") 


class MenuAccueil(ctk.CTkFrame):

    def __init__(self, master, on_calculatrice, on_documentation):
        super().__init__(master)

        centre = ctk.CTkFrame(self, fg_color="transparent")
        centre.place(relx=0.5, rely=0.5, anchor="center")

        self.logo = self._charger_logo()
        if self.logo is not None:
            ctk.CTkLabel(centre, image=self.logo, text="").pack(pady=(0, 10))

        ctk.CTkLabel(centre, text="Calculatrice graphique",
                     font=("Arial", 40, "bold")).pack()
        ctk.CTkLabel(centre, text="Visualisez des fonctions mathématiques en 2D",
                     font=("Arial", 16), text_color="gray").pack(pady=(5, 30))

        cartes = ctk.CTkFrame(centre, fg_color="transparent")
        cartes.pack()
        self._carte(cartes, 0, "Calculatrice graphique",
                    "Tracez des fonctions, ajustez a, b et c, placez des points.",
                    on_calculatrice)
        self._carte(cartes, 1, "Documentation",
                    "Comment utiliser les touches, les curseurs et les fichiers CSV.",
                    on_documentation)
        
    def _carte(self, parent, colonne, titre, description, commande):
        actif = commande is not None
        bouton = ctk.CTkButton(
            parent, text=f"{titre}\n\n{textwrap.fill(description, 26)}",
            width=250, height=170, corner_radius=16,
            font=("Arial", 16),
            command=commande, state="normal" if actif else "disabled")
        bouton.grid(row=0, column=colonne, padx=12, pady=5)

    def _charger_logo(self, largeur=160):
        try:
            image = Image.open(LOGO)
            hauteur = int(largeur * image.height / image.width)
            return ctk.CTkImage(light_image=image, dark_image=image,
                                size=(largeur, hauteur))
        except Exception:
            return None    