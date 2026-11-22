from pathlib import Path

import matplotlib
import numpy as np

matplotlib.use("Agg")
import matplotlib.pyplot as plt

OUT = Path(__file__).parent / "assets"
OUT.mkdir(exist_ok=True)


def crear(nombre, titulo, fase):
    fig = plt.figure(figsize=(16, 4), dpi=100)
    ax = fig.add_axes([0, 0, 1, 1])
    ax.axis("off")
    ax.imshow(np.linspace(0, 1, 256).reshape(1, -1), extent=[0, 16, 0, 4],
              aspect="auto", cmap="Blues_r", vmin=-0.2, vmax=1.6)
    x = np.linspace(0, 16, 1200)
    for k in range(8):
        y = 2 + 0.7 * np.sin(1.4 * x + fase + k * 0.45) * np.exp(-((x - 11) / 5) ** 2) + (k - 3.5) * 0.22
        ax.plot(x, y, color="white", alpha=0.15 + 0.08 * k, lw=1.4)
    ax.set_xlim(0, 16)
    ax.set_ylim(0, 4)
    if titulo:
        ax.text(0.8, 2, titulo, color="white", fontsize=34, weight="bold", va="center")
    fig.savefig(OUT / f"{nombre}.png")
    plt.close(fig)


crear("portada", "", 0.0)
crear("apuntes", "Apuntes", 1.0)
crear("ejercicios", "Ejercicios", 2.0)
print("Imágenes creadas en", OUT)