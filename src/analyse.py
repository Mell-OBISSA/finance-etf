"""
Investir en ETF sur le long terme : la force des versements reguliers
Projet personnel - Mell Florda OBISSA

Je privilegie une approche simple pour mon epargne : un ETF large, des
versements reguliers (chaque mois, quoi qu'il arrive), et le temps long.
Ce projet met des chiffres sur cette strategie, a partir de l'histoire de
l'indice S&P 500 (proxy d'un ETF actions large), dividendes reinvestis et
inflation prise en compte.

Donnees publiques (Robert Shiller, via datahub.io) : S&P 500 mensuel depuis
1871, dividendes, et indice des prix a la consommation. Chargees depuis une
URL publique, rien n'est stocke dans le depot.
"""

import os
import numpy as np
import pandas as pd
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import seaborn as sns

URL = "https://raw.githubusercontent.com/datasets/s-and-p-500/main/data/data.csv"
FIG = os.path.join(os.path.dirname(__file__), "..", "figures")
os.makedirs(FIG, exist_ok=True)
sns.set_theme(style="whitegrid", palette="deep")
plt.rcParams["figure.dpi"] = 120
plt.rcParams["axes.titleweight"] = "bold"


def charger():
    d = pd.read_csv(URL)
    d["Date"] = pd.to_datetime(d["Date"])
    d = d[d["SP500"] > 0].copy()
    # valeurs manquantes recentes : on remplace 0 par NaN et on reporte
    for c in ["Dividend", "Consumer Price Index"]:
        d[c] = d[c].replace(0, np.nan).ffill()
    # indice rendement total : on reinvestit le dividende mensuel (annuel / 12)
    prix = d["SP500"].values
    div_mensuel = (d["Dividend"].fillna(0).values) / 12.0
    ret = np.empty(len(d))
    ret[0] = 0.0
    for i in range(1, len(d)):
        ret[i] = (prix[i] + div_mensuel[i]) / prix[i - 1] - 1.0
    d["tr"] = (1 + pd.Series(ret, index=d.index)).cumprod()  # indice rendement total
    d["cpi"] = d["Consumer Price Index"]
    d = d.set_index("Date")
    return d


def simulation_dca(idx, versement=100.0):
    """Versement fixe chaque mois. Retourne valeur du portefeuille et total verse."""
    parts = (versement / idx).cumsum()       # parts accumulees
    valeur = parts * idx
    verse = pd.Series(versement, index=idx.index).cumsum()
    return valeur, verse


def fig_croissance_long_terme(d):
    reel = d["tr"] / d["cpi"] * d["cpi"].iloc[0]
    plt.figure(figsize=(9.5, 5.5))
    plt.plot(d.index, d["tr"], lw=1.8, label="Nominal (dividendes reinvestis)", color="#2b6cb0")
    plt.plot(reel.index, reel, lw=1.8, label="Reel (corrige de l'inflation)", color="#c05621")
    plt.yscale("log")
    plt.title("S&P 500, rendement total depuis 1871 (echelle logarithmique)")
    plt.xlabel("Annee")
    plt.ylabel("Indice (base 1 en 1871)")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "01_croissance_long_terme.png"))
    plt.close()


def fig_dca_recent(d, annees=25, versement=100.0):
    debut = d.index.max() - pd.DateOffset(years=annees)
    idx = d.loc[d.index >= debut, "tr"]
    valeur, verse = simulation_dca(idx, versement)
    plt.figure(figsize=(9.5, 5.5))
    plt.fill_between(verse.index, 0, verse.values, color="#cbd5e0", label="Total verse")
    plt.plot(valeur.index, valeur.values, lw=2.2, color="#2b6cb0", label="Valeur du portefeuille")
    plt.title(f"Versements de {versement:.0f} euros par mois pendant {annees} ans")
    plt.xlabel("Annee")
    plt.ylabel("Euros")
    plt.legend()
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "02_simulation_versements.png"))
    plt.close()
    return valeur.iloc[-1], verse.iloc[-1]


def fig_robustesse_depart(d, duree=20, versement=100.0):
    """Multiple final d'un DCA de 'duree' ans selon l'annee de depart."""
    res = {}
    for an in range(1950, d.index.max().year - duree + 1):
        fenetre = d.loc[(d.index.year >= an) & (d.index.year < an + duree), "tr"]
        if len(fenetre) < duree * 12 - 2:
            continue
        valeur, verse = simulation_dca(fenetre, versement)
        res[an] = valeur.iloc[-1] / verse.iloc[-1]
    s = pd.Series(res)
    plt.figure(figsize=(9.5, 5.5))
    ax = sns.barplot(x=s.index, y=s.values, color="#2b6cb0")
    ax.set_title(f"Resultat d'un plan de {duree} ans selon l'annee de depart")
    ax.set_xlabel("Annee de depart du plan")
    ax.set_ylabel("Valeur finale / total verse")
    ax.axhline(1, color="grey", lw=1, ls="--")
    for i, lab in enumerate(ax.get_xticklabels()):
        lab.set_visible(i % 5 == 0)
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "03_robustesse_depart.png"))
    plt.close()
    return s


def fig_drawdown(d):
    sousfenetre = d.loc[d.index >= "1960-01-01", "tr"]
    plafond = sousfenetre.cummax()
    dd = (sousfenetre / plafond - 1) * 100
    plt.figure(figsize=(9.5, 4.8))
    plt.fill_between(dd.index, dd.values, 0, color="#c53030", alpha=0.6)
    plt.title("Les pires reculs depuis un sommet (S&P 500, depuis 1960)")
    plt.xlabel("Annee")
    plt.ylabel("Recul depuis le dernier sommet (%)")
    plt.tight_layout()
    plt.savefig(os.path.join(FIG, "04_pires_reculs.png"))
    plt.close()
    return dd.min()


def main():
    d = charger()
    print(f"Donnees : {d.index.min().date()} -> {d.index.max().date()}")
    fig_croissance_long_terme(d)
    vf, vs = fig_dca_recent(d, annees=25, versement=100.0)
    print(f"\nPlan de 100 euros/mois sur 25 ans : total verse {vs:,.0f} euros, "
          f"valeur finale {vf:,.0f} euros (soit x{vf/vs:.1f}).")
    s = fig_robustesse_depart(d, duree=20)
    print(f"Plan de 20 ans : multiple final entre x{s.min():.1f} et x{s.max():.1f} "
          f"selon l'annee de depart (mediane x{s.median():.1f}).")
    pire = fig_drawdown(d)
    print(f"Pire recul depuis un sommet depuis 1960 : {pire:.0f} %.")
    print("\nCe que ca montre : les versements reguliers lissent le prix d'achat,")
    print("et sur le long terme le resultat reste positif quelle que soit l'annee de depart,")
    print("a condition de tenir pendant les fortes baisses.")
    print("Figures enregistrees dans figures/.")


if __name__ == "__main__":
    main()
