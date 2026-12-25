"""Escreve docs/ANALISE.md com perguntas, respostas e recomendações calculadas da base fictícia."""
from pathlib import Path

from service_desk_analytics.pipeline import calculate_kpis, load_tickets

ROOT = Path(__file__).resolve().parents[1]
OUTAGE = ["2026-08", "2026-09"]
AFTER_TRIAGE = ["2026-10", "2026-11"]


def number(value, digits=1):
    return f"{value:,.{digits}f}".replace(",", "_").replace(".", ",").replace("_", ".")


def sla(frame):
    return float(frame["sla_met"].astype("Float64").mean() * 100)


def facts(frame):
    """Números citados no texto, em um só lugar, para que os testes também possam conferi-los."""
    frame = frame.assign(month=frame["opened_at"].dt.strftime("%Y-%m"))
    network = frame["category"].eq("Conectividade")
    outage = frame["month"].isin(OUTAGE)
    after = frame["month"].isin(AFTER_TRIAGE)
    equipment = frame["category"].eq("Equipamento")
    missed = frame["sla_met"].eq(False).fillna(False)
    open_tickets = frame.loc[frame["resolved_at"].isna()]
    age = (frame["opened_at"].max() - open_tickets["opened_at"]).dt.days
    return {
        "total": len(frame),
        "sla": sla(frame),
        "sla_outage": sla(frame[outage]),
        "sla_rest": sla(frame[~outage]),
        "network_outage": sla(frame[outage & network]),
        "network_rest": sla(frame[~outage & network]),
        "others_outage": sla(frame[outage & ~network]),
        "others_rest": sla(frame[~outage & ~network]),
        "equipment_sla": sla(frame[equipment]),
        "equipment_share": float(equipment.mean() * 100),
        "equipment_missed_share": float((missed & equipment).sum() / missed.sum() * 100),
        "equipment_p90": float(frame.loc[equipment, "solution_hours"].quantile(0.90)),
        "response_before": float(frame.loc[~after, "response_hours"].median()),
        "response_after": float(frame.loc[after, "response_hours"].median()),
        "open": len(open_tickets),
        "open_old": int(age.gt(30).sum()),
    }


def render(f, quality):
    return f"""# O que os dados mostram

Estudo gerado por `python scripts/analysis.py`. A base é fictícia: {number(f['total'], 0)} chamados abertos entre
dezembro de 2025 e novembro de 2026. Os padrões foram colocados de propósito no
[gerador](../scripts/generate_tickets.py), para mostrar como a análise os encontra.

## 1. Por que o SLA caiu em agosto e setembro?

O SLA foi de **{number(f['sla_outage'])}%** nesses dois meses, contra **{number(f['sla_rest'])}%** no resto do período.

| Grupo | Agosto e setembro | Outros meses |
| --- | ---: | ---: |
| Conectividade | {number(f['network_outage'])}% | {number(f['network_rest'])}% |
| Outras categorias | {number(f['others_outage'])}% | {number(f['others_rest'])}% |

A queda está concentrada em **Conectividade**. As outras categorias quase não mudaram.

**Recomendação:** investigar como uma falha única, e não chamado a chamado.

## 2. Onde está o maior problema do ano?

Em **Equipamento**. Só **{number(f['equipment_sla'])}%** dos chamados são resolvidos no prazo. A categoria tem
{number(f['equipment_share'])}% do volume e **{number(f['equipment_missed_share'])}% de todos os prazos perdidos**.
Um em cada dez leva mais de {number(f['equipment_p90'], 0)} horas.

**Recomendação:** rever o prazo combinado ou manter peças de reposição, porque trocar equipamento demora mais.

## 3. A nova triagem funcionou?

A primeira resposta passou de **{number(f['response_before'])} h** para **{number(f['response_after'])} h** (mediana) a partir de outubro.

**Cuidado:** isso mostra que os dois fatos aconteceram juntos. Para afirmar a causa, seria preciso comparar com
uma equipe que não mudou a triagem.

## 4. O que está parado?

No fim do período, **{f['open']}** chamados estavam sem solução, e **{f['open_old']}** deles havia mais de 30 dias.

**Recomendação:** uma revisão semanal dos chamados com mais de 30 dias.

## Qualidade dos dados

| Controle | Quantidade |
| --- | ---: |
| Linhas lidas | {number(quality['input_rows'], 0)} |
| Repetidas, removidas | {quality['duplicates_removed']} |
| Com data inválida ou invertida, separadas | {quality['rejected_rows']} |
| Usadas na análise | {number(quality['selected_rows'], 0)} |

## Limites

- Os tempos são em horas corridas, não em horas úteis.
- Chamados sem prazo ou sem solução não entram no cálculo do SLA.
- Não há histórico de troca de fila nem de reabertura.
"""


def main():
    frame = load_tickets(ROOT / "data/tickets.csv")
    assert calculate_kpis(frame)["opened"] == len(frame)
    target = ROOT / "docs/ANALISE.md"
    target.write_text(render(facts(frame), frame.attrs["quality"]), encoding="utf-8", newline="\n")
    print(target.relative_to(ROOT).as_posix())


if __name__ == "__main__":
    main()
