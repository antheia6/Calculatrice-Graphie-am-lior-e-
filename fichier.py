import pandas as pd
import math


def saveCSV(chemin, points, segments):
    lignes = []
    for x, y in points:
        lignes.append(["point", round(x,6), round(y,6)])
    for i, j in segments:
        lignes.append(["segment", i, j])

    df = pd.DataFrame(lignes, columns=["type", "a", "b"])
    df.to_csv(chemin, index=False)

    #on sépare les points et segments en type et on met les coordonées
    # a et b en int pour les segment et float pour les points 


def chargeCSV(chemin):
    df = pd.read_csv(chemin)

    points = []
    segments = []

    for _, ligne in df.iterrows():
        if ligne["type"] == "point":
            points.append((float(ligne["a"]), float(ligne["b"])))

        elif ligne["type"] == "segment":
            segments.append((int(ligne["a"]), int(ligne["b"])))

    for x, y in points:
        if not math.isfinite(x) or not math.isfinite(y):
            raise ValueError("Coordonnées invalides")

    for i, j in segments:
        if not (0 <= i < len(points) and 0 <= j < len(points)) or i == j:
            raise ValueError("Segment invalide")

    return points, segments