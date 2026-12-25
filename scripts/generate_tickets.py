"""Gera a base fictícia de chamados usada na demonstração.

Nenhum dado vem de empresa real. Os padrões abaixo foram escolhidos para que a análise
tenha o que encontrar, e estão descritos no README:

- mais chamados às segundas e em horário comercial;
- em agosto e setembro, uma falha prolongada de Conectividade aumenta volume e tempo;
- a partir de outubro, uma triagem melhor reduz o tempo da primeira resposta;
- alguns registros repetidos, com data inválida ou sem prazo, para testar o tratamento.

A semente fixa garante o mesmo arquivo a cada execução.
"""
from __future__ import annotations

import argparse
import csv
import math
from datetime import date, datetime, timedelta, timezone
from pathlib import Path
from random import Random

ROOT = Path(__file__).resolve().parents[1]
START = date(2025, 12, 1)
SNAPSHOT = datetime(2026, 11, 30, 23, 59, tzinfo=timezone.utc)
HEADER = ["ticket_id", "opened_at", "first_response_at", "resolved_at", "closed_at",
          "sla_due_at", "category", "urgency", "owner", "status"]

MONTH_FACTOR = {12: 0.85, 1: 0.90, 2: 0.95, 3: 1.08, 4: 1.00, 5: 1.00,
                6: 0.95, 7: 1.00, 8: 1.30, 9: 1.22, 10: 1.00, 11: 0.95}
WEEKDAY_VOLUME = [11.5, 9.6, 9.0, 8.8, 8.4, 1.8, 1.2]
CATEGORIES = {"Acesso": 0.34, "Aplicação": 0.22, "Conectividade": 0.20, "Equipamento": 0.14, "Monitoramento": 0.10}
SOLUTION_MEDIAN = {"Acesso": 2.5, "Aplicação": 8.0, "Conectividade": 6.0, "Equipamento": 20.0, "Monitoramento": 3.5}
URGENCIES = {"Alta": 0.20, "Média": 0.50, "Baixa": 0.30}
SLA_HOURS = {"Alta": 8, "Média": 24, "Baixa": 72}
RESPONSE_MEDIAN = {"Alta": 0.5, "Média": 1.4, "Baixa": 3.6}
URGENCY_SPEED = {"Alta": 0.6, "Média": 1.0, "Baixa": 1.8}
OWNERS = {"Ana": 0.21, "Bruno": 0.19, "Caio": 0.17, "Diana": 0.16, "Edu": 0.14, "Fernanda": 0.13}


def pick(rng: Random, weights: dict[str, float]) -> str:
    target = rng.random() * sum(weights.values())
    for name, weight in weights.items():
        target -= weight
        if target < 0:
            return name
    return name


def lognormal(rng: Random, median: float, sigma: float) -> float:
    # Box-Muller com rng.random(), cuja sequência é estável entre versões do Python.
    normal = math.sqrt(-2 * math.log(1 - rng.random())) * math.cos(2 * math.pi * rng.random())
    return median * math.exp(sigma * normal)


def stamp(value: datetime | None) -> str:
    return "" if value is None else value.strftime("%Y-%m-%dT%H:%M:00Z")


def build_ticket(rng: Random, day: date) -> dict[str, object]:
    outage = day.month in (8, 9)
    business = day.weekday() < 5 and rng.random() < 0.88
    hour = 8 + 10 * (rng.random() + rng.random()) / 2 if business else 24 * rng.random()
    opened = datetime(day.year, day.month, day.day, tzinfo=timezone.utc) + timedelta(minutes=int(hour * 60))

    weights = dict(CATEGORIES)
    if outage:
        weights["Conectividade"] *= 2.4
    category = pick(rng, weights)
    urgency = pick(rng, URGENCIES)

    triage = 0.6 if day.year == 2026 and day.month >= 10 else 1.0
    response = max(0.05, lognormal(rng, RESPONSE_MEDIAN[urgency] * triage, 0.75))
    slow = 2.4 if outage and category == "Conectividade" else 1.0
    solution = response + max(0.1, lognormal(rng, SOLUTION_MEDIAN[category] * URGENCY_SPEED[urgency] * slow, 0.85))
    stuck = rng.random() < 0.006
    closing = 1 + 47 * rng.random()

    first = opened + timedelta(minutes=round(response * 60))
    resolved = None if stuck else opened + timedelta(minutes=round(solution * 60))
    closed = resolved + timedelta(minutes=round(closing * 60)) if resolved and rng.random() < 0.88 else None
    first = first if first <= SNAPSHOT else None
    resolved = resolved if resolved and resolved <= SNAPSHOT else None
    closed = closed if resolved and closed and closed <= SNAPSHOT else None
    due = None if rng.random() < 0.02 else opened + timedelta(hours=SLA_HOURS[urgency])

    if closed:
        status = "Fechado"
    elif resolved:
        status = "Resolvido"
    else:
        status = "Em andamento" if first else "Aberto"
    return {"opened_at": opened, "first_response_at": first, "resolved_at": resolved, "closed_at": closed,
            "sla_due_at": due, "category": category, "urgency": urgency, "owner": pick(rng, OWNERS), "status": status}


def generate(seed: int = 20261130) -> list[dict[str, str]]:
    rng = Random(seed)
    tickets = []
    day = START
    while day <= SNAPSHOT.date():
        expected = WEEKDAY_VOLUME[day.weekday()] * MONTH_FACTOR[day.month]
        amount = int(expected * (0.7 + 0.6 * rng.random()) + rng.random())
        tickets.extend(build_ticket(rng, day) for _ in range(amount))
        day += timedelta(days=1)
    tickets.sort(key=lambda ticket: ticket["opened_at"])

    rows = []
    for number, ticket in enumerate(tickets, start=1):
        row = {"ticket_id": f"SD-{number:05d}"}
        row.update({key: stamp(value) if key.endswith("_at") else str(value) for key, value in ticket.items()})
        rows.append(row)

    # Sujeira proposital: datas invertidas, datas impossíveis e linhas repetidas.
    for index in sorted({int(rng.random() * len(rows)) for _ in range(9)}):
        if index % 2:
            rows[index]["first_response_at"] = "2025-11-30T00:00:00Z"
        else:
            rows[index]["first_response_at"] = "2026-13-40T25:61:00Z"
    for index in sorted({int(rng.random() * len(rows)) for _ in range(16)}, reverse=True):
        rows.insert(index + 1, dict(rows[index]))
    return rows


def main() -> None:
    parser = argparse.ArgumentParser(description="Gera a base fictícia de chamados.")
    parser.add_argument("--output", default=str(ROOT / "data/tickets.csv"))
    parser.add_argument("--seed", type=int, default=20261130)
    args = parser.parse_args()
    rows = generate(args.seed)
    target = Path(args.output)
    target.parent.mkdir(parents=True, exist_ok=True)
    with target.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.DictWriter(stream, fieldnames=HEADER, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)
    print(f"{len(rows)} linhas gravadas em {target}")


if __name__ == "__main__":
    main()
