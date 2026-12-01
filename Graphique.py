import math
from matplotlib.figure import Figure
from matplotlib.backends.backend_tkagg import FigureCanvasTkAgg, NavigationToolbar2Tk
import customtkinter as ctk
import numpy as np


class Graphique(ctk.CTkFrame):
    def __init__(self, master, avec_barre=True):
        super().__init__(master)
        self.fig = Figure(figsize=(6, 5), dpi=100)
        self.ax = self.fig.add_subplot(111)
        self.canvas = FigureCanvasTkAgg(self.fig, master=self)
        self.barre = None
        if avec_barre:
            cadre_barre = ctk.CTkFrame(self)
            cadre_barre.pack(side="bottom", fill="x")
            self.barre = NavigationToolbar2Tk(self.canvas, cadre_barre, pack_toolbar=False)
            self.barre.grid(row=0, column=0, sticky="w")
        self.canvas.get_tk_widget().pack(fill="both", expand=True)
        self.fenetre = (-10, 10, -10, 10)
        self.artistes_geo = []   
        self.on_clic = None     
        self.canvas.mpl_connect("button_press_event", self._clic)
        self.courbes = []              
        self.marques = []              
        self.artistes_marques = []
        self.vecteurs = []
        self.artistes_vecteurs = []
        self.repere = None             
        self.info = None              
        self.dernier_survol = None
        self.canvas.mpl_connect("motion_notify_event", self._survol)
        self._axes()

    def _axes(self):
        xmin, xmax, ymin, ymax = self.fenetre
        self.ax.set_xlim(xmin, xmax)
        self.ax.set_ylim(ymin, ymax)
        self.ax.grid(True, alpha=0.3)
        self.canvas.draw()
        if self.barre:
            self.barre.update()

    def tracer(self, xs, ys, couleur="tab:blue"):
        self.ax.plot(xs, ys, color=couleur)
        self.courbes.append((xs, ys))
        self.canvas.draw()

    def effacer(self):
        self.ax.clear()
        self.artistes_geo = []
        self.artistes_vecteurs = []
        self.courbes = []
        self.repere = None
        self.info = None
        self.dernier_survol = None
        self.artistes_marques = []
        self._axes()
        self.dessiner_marques()

    
    def _clic(self, event):
        if event.inaxes != self.ax or event.button != 1:
            return
        
        if self.barre is not None and self.barre.mode != "":
            return
        if self.on_clic:
            self.on_clic(event.xdata, event.ydata)

    def indice_point_proche(self, points, x, y, rayon=10):
        """Retourne l'indice du point à moins de `rayon` pixels de (x, y), sinon None."""
        cx, cy = self.ax.transData.transform((x, y))
        for k, (px, py) in enumerate(points):
            ppx, ppy = self.ax.transData.transform((px, py))
            if (ppx - cx) ** 2 + (ppy - cy) ** 2 <= rayon ** 2:
                return k
        return None

    def dessiner_geometrie(self, points, selection, segments):
        for a in self.artistes_geo:
            a.remove()
        self.artistes_geo = []

        for i, j in segments:
            (x1, y1), (x2, y2) = points[i], points[j]
            ligne, = self.ax.plot([x1, x2], [y1, y2], color="tab:green", linewidth=2)
            longueur = math.hypot(x2 - x1, y2 - y1)
            texte = self.ax.annotate(f"{longueur:.2f}", ((x1 + x2) / 2, (y1 + y2) / 2),
                                     textcoords="offset points", xytext=(0, 6),
                                     ha="center", color="tab:green")
            self.artistes_geo += [ligne, texte]

        for k, (x, y) in enumerate(points):
            couleur = "tab:orange" if k in selection else "tab:red"
            point, = self.ax.plot(x, y, "o", color=couleur, markersize=8)
            nom = self.ax.annotate(chr(65 + k % 26), (x, y),
                                   textcoords="offset points", xytext=(7, 7))
            self.artistes_geo += [point, nom]

        self.canvas.draw()

    def dessiner_vecteurs(self, vecteurs):
        for artiste in self.artistes_vecteurs:
            artiste.remove()

        self.artistes_vecteurs = []
        for v in vecteurs:
            x, y = v["origine"]
            dx, dy = v["composantes"]
            couleur = v["couleur"]
            fleche = self.ax.quiver(
                x, y, dx, dy,
                angles="xy",
                scale_units="xy",
                scale=1,
                color=couleur,
                width=0.006
            )

            texte = self.ax.annotate(
                f"({dx:.2f} ; {dy:.2f})",
                (x + dx, y + dy),
                color=couleur,
                xytext=(5, 5),
                textcoords="offset points"
            )

            self.artistes_vecteurs += [fleche, texte]

        self.canvas.draw_idle()

    def point_courbe_proche(self, event, rayon=12):
        meilleur, dmin = None, rayon
        for xs, ys in self.courbes:
            xs = np.asarray(xs, dtype=float)
            ys = np.asarray(ys, dtype=float)
            ok = np.isfinite(ys)
            if not ok.any():
                continue
            xs, ys = xs[ok], ys[ok]
            pixels = self.ax.transData.transform(np.column_stack((xs, ys)))
            d = np.hypot(pixels[:, 0] - event.x, pixels[:, 1] - event.y)
            k = d.argmin()
            if d[k] < dmin:
                dmin, meilleur = d[k], (float(xs[k]), float(ys[k]))
        return meilleur

    def _survol(self, event):
        if event.inaxes != self.ax or not self.courbes or \
        (self.barre is not None and self.barre.mode != ""):
            self._cacher_info()
            return
        p = self.point_courbe_proche(event)
        if p is None:
            self._cacher_info()
            return
        x, y = p
        self.dernier_survol = p
        if self.repere is None:
            self.repere, = self.ax.plot([x], [y], "o", color="black", markersize=6, zorder=6)
            self.info = self.ax.annotate("", (x, y), textcoords="offset points", xytext=(10, 10),
                                        bbox=dict(boxstyle="round", fc="white", ec="gray"), zorder=7)
        self.repere.set_data([x], [y])
        self.info.xy = (x, y)
        self.info.set_text(f"x = {x:.2f}\ny = {y:.2f}")
        self.canvas.draw_idle()

    def _cacher_info(self):
        self.dernier_survol = None
        if self.repere is not None:
            self.repere.remove()
            self.info.remove()
            self.repere = self.info = None
            self.canvas.draw_idle()

    def marquer_survol(self):
        p = self.dernier_survol
        if p is None:
            return
        if p in self.marques:
            self.marques.remove(p)
        else:
            self.marques.append(p)
        self.dessiner_marques()

    def effacer_marques(self):
        self.marques = []
        self.dessiner_marques()

    def dessiner_marques(self):
        for a in self.artistes_marques:
            a.remove()
        self.artistes_marques = []
        for x, y in self.marques:
            pt, = self.ax.plot(x, y, "o", color="tab:red", markersize=8, zorder=5)
            txt = self.ax.annotate(f"({x:.2f} ; {y:.2f})", (x, y),
                                textcoords="offset points", xytext=(8, -14))
            self.artistes_marques += [pt, txt]
        self.canvas.draw_idle()


#brouillon méthode à créer = axes, tracer, effacer, peut-être zoom, exporter le graphique/ enregistrer, geometrie pour segments
#fonction qui affiche la valeur de la fonction de la courbe
