# Service Desk no Power BI

Projeto no formato PBIP, com modelo estrela, medidas DAX e duas páginas: **Resumo** e **Detalhes**. Os dados são
fictícios e ficam dentro do modelo, então o arquivo abre sem senha e sem caminho local.

## Modelo

```mermaid
erDiagram
  DimDate ||--o{ FactTickets : "abertura (ativa) e resolução (inativa)"
  DimCategory ||--o{ FactTickets : CategoryKey
  DimOwner ||--o{ FactTickets : OwnerKey
```

| Página | O que mostra |
| --- | --- |
| Resumo | Chamados, SLA, P90 de solução e backlog; SLA e volume por mês; SLA e P90 por categoria; filtros de mês e analista |
| Detalhes | Um chamado por linha |

As medidas estão em [`measures.dax`](measures.dax). `Resolvidos por data` usa `USERELATIONSHIP` para trocar a data de
abertura pela de resolução.

## Como abrir e conferir

1. Baixe o repositório e abra `ServiceDesk.pbip` no Power BI Desktop. Em versões antigas, ative antes o formato PBIP nas opções.
2. Clique em **Atualizar**.
3. Compare os cartões, sem filtro, com [`expected_metrics.json`](expected_metrics.json): 2.635 chamados, SLA de 87,9%,
   P90 de 30,9 h e 20 em backlog.
4. Escolha agosto e setembro no filtro de mês. O SLA deve cair para 82,7%.

## Estado

- Arquivos do relatório validados contra os esquemas oficiais da Microsoft (`python scripts/validate_powerbi.py`).
- Relacionamentos, colunas e dados do modelo conferidos por testes.
- **Falta conferir no Power BI Desktop** a abertura, as medidas e o visual.

Para refazer o modelo: `python scripts/build_powerbi.py`.
