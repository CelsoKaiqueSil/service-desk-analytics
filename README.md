# Service Desk Analytics

![Service Desk Analytics: capa ilustrativa de dados e automação](docs/images/cover.png)

[![CI](https://github.com/CelsoKaiqueSil/service-desk-analytics/actions/workflows/ci.yml/badge.svg)](https://github.com/CelsoKaiqueSil/service-desk-analytics/actions/workflows/ci.yml)

**Por que o atendimento atrasou, e o que fazer?** Este projeto transforma chamados de suporte em indicadores de
SLA, backlog e tempo de solução, com Python, Excel e um modelo de Power BI.

![Indicadores de SLA, volume e tempo de resposta por mês](docs/images/preview.png)

## O que a análise encontrou

- **O SLA caiu de 89% para 83% em agosto e setembro.** A queda veio de Conectividade, que foi de 93% para 73%.
- **Equipamento é o maior problema do ano:** tem 13% dos chamados e metade de todos os prazos perdidos.
- **A primeira resposta ficou mais rápida em outubro:** de 1,5 h para 0,9 h, depois de uma nova triagem.

Perguntas, tabelas e recomendações estão no [estudo completo](docs/ANALISE.md).

> **Dados fictícios.** São 2.635 chamados em 12 meses, criados pelo [gerador](scripts/generate_tickets.py). Os padrões
> foram colocados de propósito, para mostrar como a análise os encontra.

[Baixar o Excel](docs/examples/service_desk.xlsx) · [Modelo Power BI](powerbi/README.md) · [Como executar](#como-executar)

## Como funciona

```mermaid
flowchart LR
    A["2.660 linhas (CSV)"] --> B["Limpeza e validação"]
    B --> C["Cálculo de SLA e tempos"]
    C --> D["Excel"]
    C --> E["Modelo estrela<br>Power BI e DAX"]
    C --> F["Estudo e gráficos"]
    B --> G["Registros rejeitados<br>com o motivo"]
```

| Parte | Onde está |
| --- | --- |
| Limpeza, regras e indicadores | [`pipeline.py`](src/service_desk_analytics/pipeline.py) |
| Modelo estrela, relacionamentos e medidas DAX | [`powerbi/`](powerbi/README.md) |
| Estudo com recomendações | [`docs/ANALISE.md`](docs/ANALISE.md) |
| Testes | [`tests/`](tests) |

## Regras de cálculo

- **SLA cumprido:** resolvido até o prazo, entre os chamados resolvidos que têm prazo. Sem prazo, o resultado fica desconhecido.
- **Backlog:** chamados abertos ou em andamento no fim do período.
- **P90:** 90% dos chamados levaram até esse tempo. Mostra os casos lentos que a média esconde.
- **Repetidos:** linhas idênticas são removidas. Se o mesmo chamado aparece com dados diferentes, o processo para e avisa.
- **Datas inválidas ou invertidas:** saem do cálculo e vão para a aba Qualidade, com o motivo.

## Como executar

```bash
python -m venv .venv
source .venv/bin/activate      # Windows: .\.venv\Scripts\Activate.ps1
python -m pip install -e ".[dev]"

service-desk-report --input data/tickets.csv --output output/service_desk.xlsx
python -m pytest -q
```

Para olhar só um período: `service-desk-report --start 2026-08-01 --end 2026-09-30`. Entram os chamados abertos nessas
datas. Respostas e soluções depois do fim não contam, como se o relatório fosse tirado naquele dia.

Outros comandos: `scripts/generate_tickets.py` recria a base, `scripts/analysis.py` refaz o estudo,
`scripts/preview.py` refaz a imagem e `scripts/build_powerbi.py` refaz o modelo.

## Limites

- Os tempos são em horas corridas, não em horas úteis.
- Não há histórico de troca de fila nem de reabertura.
- O modelo de Power BI ainda precisa ser conferido no Power BI Desktop. A imagem acima foi feita em Python.
