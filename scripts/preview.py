"""Desenha a imagem de resultado do README a partir da base fictícia (não é captura do Power BI)."""
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt

from service_desk_analytics.pipeline import calculate_kpis, load_tickets, monthly_summary

ROOT = Path(__file__).resolve().parents[1]
SURFACE, INK, MUTED, GRID = "#ffffff", "#12263a", "#5b6b7b", "#e3e8ed"
MAIN, ACCENT, NEUTRAL = "#0b7a8f", "#c2571a", "#b8c4ce"
MONTHS = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]


def number(value, digits=0):
    return f"{value:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def style(ax, title, grid="y"):
    ax.set_facecolor(SURFACE)
    ax.set_title(title, loc="left", fontsize=12.5, color=INK, weight="bold", pad=12)
    ax.spines[["top", "right", "left"]].set_visible(False)
    ax.spines["bottom"].set_color(GRID)
    ax.tick_params(length=0, colors=MUTED, labelsize=10)
    ax.grid(axis=grid, color=GRID, linewidth=0.8)
    ax.set_axisbelow(True)


def main():
    frame = load_tickets(ROOT / "data/tickets.csv")
    frame.attrs = {}  # o pandas 2 tenta comparar os metadados e falha com tabelas dentro deles
    kpis = calculate_kpis(frame)
    monthly = monthly_summary(frame)
    labels = [MONTHS[int(month[5:]) - 1] for month in monthly["month"]]
    network = frame.loc[frame["category"].eq("Conectividade")].groupby(frame["opened_at"].dt.strftime("%Y-%m")).size()
    network = network.reindex(monthly["month"]).to_numpy()
    category = frame.assign(sla=frame["sla_met"].astype("Float64")).groupby("category")["sla"].mean().mul(100).sort_values()

    plt.rcParams.update({"font.family": "DejaVu Sans", "font.size": 11})
    fig = plt.figure(figsize=(13, 9), facecolor=SURFACE)
    fig.text(0.05, 0.945, "O SLA caiu em agosto e setembro, puxado por Conectividade", fontsize=20, weight="bold", color=INK)
    fig.text(0.05, 0.912, "Service Desk Analytics | base fictícia, dez/2025 a nov/2026 | tempos em horas corridas", color=MUTED)

    cards = [("Chamados", number(kpis["opened"])), ("SLA cumprido", number(kpis["sla_met_percent"], 1) + "%"),
             ("Solução, P90", number(kpis["solution_p90_hours"], 1) + " h"), ("Sem solução no fim", number(kpis["backlog"]))]
    for index, (title, value) in enumerate(cards):
        fig.text(0.05 + index * 0.235, 0.862, title, color=MUTED)
        fig.text(0.05 + index * 0.235, 0.803, value, fontsize=27, weight="bold", color=INK)

    ax = fig.add_axes([0.065, 0.455, 0.40, 0.265])
    style(ax, "SLA cumprido por mês (%)")
    values = monthly["sla_met_percent"].astype(float).to_numpy()
    ax.plot(labels, values, color=MAIN, linewidth=2, marker="o", markersize=6, markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.set_ylim(70, 100)
    for index in (0, int(values.argmin()), len(values) - 1):
        below = index == values.argmin()
        ax.annotate(number(values[index], 1), (index, values[index]), textcoords="offset points",
                    xytext=(0, -18 if below else 10), ha="center", color=INK, weight="bold")

    ax = fig.add_axes([0.555, 0.455, 0.40, 0.265])
    style(ax, "Chamados por mês")
    others = monthly["tickets"].to_numpy() - network
    ax.bar(labels, network, width=0.62, color=ACCENT, edgecolor=SURFACE, linewidth=1.5, label="Conectividade")
    ax.bar(labels, others, width=0.62, bottom=network, color=NEUTRAL, edgecolor=SURFACE, linewidth=1.5, label="Outras categorias")
    ax.legend(loc="upper left", bbox_to_anchor=(0, 1.02), ncols=2, frameon=False, fontsize=9.5, labelcolor=MUTED)
    ax.set_ylim(0, monthly["tickets"].max() * 1.28)

    ax = fig.add_axes([0.135, 0.085, 0.33, 0.265])
    style(ax, "SLA cumprido por categoria (%)", grid="x")
    ax.barh(category.index, category.astype(float), height=0.56, color=MAIN)
    ax.set_xlim(0, 112)
    ax.set_xticks([0, 25, 50, 75, 100])
    for index, value in enumerate(category.astype(float)):
        ax.text(value + 1.5, index, number(value, 1), va="center", color=INK, weight="bold")

    ax = fig.add_axes([0.555, 0.085, 0.40, 0.265])
    style(ax, "Primeira resposta, mediana por mês (h)")
    response = monthly["response_median_hours"].astype(float).to_numpy()
    ax.plot(labels, response, color=MAIN, linewidth=2, marker="o", markersize=6, markeredgecolor=SURFACE, markeredgewidth=1.5)
    ax.set_ylim(0, response.max() * 1.3)
    ax.yaxis.set_major_formatter(lambda value, _: number(value, 1))
    for index in (0, len(response) - 1):
        ax.annotate(number(response[index], 1), (index, response[index]), textcoords="offset points", xytext=(0, 10),
                    ha="center", color=INK, weight="bold")

    fig.text(0.05, 0.022, "Imagem gerada em Python por scripts/preview.py. Dados fictícios.", fontsize=9.5, color=MUTED)
    output = ROOT / "docs/images/preview.png"
    output.parent.mkdir(parents=True, exist_ok=True)
    fig.savefig(output, dpi=120)
    plt.close(fig)


if __name__ == "__main__":
    main()
