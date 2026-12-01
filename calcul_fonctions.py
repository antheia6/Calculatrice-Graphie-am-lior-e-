import numpy as np
import re


SYMBOLES = [("log₁₀", "log10"), ("log₂", "log2"), ("ln", "log"),
            ("²", "**2"), ("ˣ", "**"), ("^", "**"),
            ("×", "*"), ("÷", "/"), ("π", " pi "), ("√", "sqrt"), ("∛", "cbrt")]

def preparer(expression):
    texte = expression.strip()
    for symbole, remplacement in SYMBOLES:
        texte = texte.replace(symbole, remplacement)
    texte = re.sub(r"\b([abc])x\b", r"\1*x", texte)                              # ax -> a*x
    texte = re.sub(r"(?<![\w.])(\d+(?:\.\d+)?)\s*(?=[A-Za-z(])", r"\1*", texte)  # 2x -> 2*x
    texte = re.sub(r"\)\s*(?=[\w(])", ")*", texte)                               # )( -> )*(
    texte = re.sub(r"\b(x|e|a|b|c)\s*(?=\()", r"\1*", texte)                     # x( -> x*(
    texte = re.sub(r"\bpi\s*(?=[A-Za-z0-9(])", "pi*", texte)                     # pi x -> pi*x
    return texte

def tracer_graphique(fonctions, parametre=None, x_min=-10, x_max=10):
    x = np.linspace(x_min, x_max, 500)

    operations = {
        "x": x,
        "sin": np.sin,
        "cos": np.cos,
        "tan": np.tan,
        "sqrt": np.sqrt,
        "cbrt": np.cbrt,
        "log": np.log,
        "log10": np.log10,
        "log2": np.log2,
        "exp": np.exp,
        "abs": np.abs,
        "floor": np.floor,
        "ceil": np.ceil,
        "pi": np.pi,
        "e": np.e
    }
    operations.update(parametre or {})

    resultats = []
    for fonction in fonctions:
        try:
            expression = preparer(fonction)
            y = eval(expression, {"__builtins__": {}}, operations)

            if np.isscalar(y):
                y = np.full_like(x, y)

            resultats.append((x, y))

        except (ValueError, TypeError, SyntaxError, NameError, ZeroDivisionError):
            print("Erreur dans la fonction :", fonction)

    return resultats

#ajouter fonction forme f(x) =ax**2 + bx + c