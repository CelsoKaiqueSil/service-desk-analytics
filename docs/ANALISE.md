# O que os dados mostram

Estudo gerado por `python scripts/analysis.py`. A base é fictícia: 2.635 chamados abertos entre
dezembro de 2025 e novembro de 2026. Os padrões foram colocados de propósito no
[gerador](../scripts/generate_tickets.py), para mostrar como a análise os encontra.

## 1. Por que o SLA caiu em agosto e setembro?

O SLA foi de **82,7%** nesses dois meses, contra **89,2%** no resto do período.

| Grupo | Agosto e setembro | Outros meses |
| --- | ---: | ---: |
| Conectividade | 73,2% | 92,8% |
| Outras categorias | 87,0% | 88,3% |

A queda está concentrada em **Conectividade**. As outras categorias quase não mudaram.

**Recomendação:** investigar como uma falha única, e não chamado a chamado.

## 2. Onde está o maior problema do ano?

Em **Equipamento**. Só **52,4%** dos chamados são resolvidos no prazo. A categoria tem
13,1% do volume e **51,9% de todos os prazos perdidos**.
Um em cada dez leva mais de 94 horas.

**Recomendação:** rever o prazo combinado ou manter peças de reposição, porque trocar equipamento demora mais.

## 3. A nova triagem funcionou?

A primeira resposta passou de **1,5 h** para **0,9 h** (mediana) a partir de outubro.

**Cuidado:** isso mostra que os dois fatos aconteceram juntos. Para afirmar a causa, seria preciso comparar com
uma equipe que não mudou a triagem.

## 4. O que está parado?

No fim do período, **20** chamados estavam sem solução, e **13** deles havia mais de 30 dias.

**Recomendação:** uma revisão semanal dos chamados com mais de 30 dias.

## Qualidade dos dados

| Controle | Quantidade |
| --- | ---: |
| Linhas lidas | 2.660 |
| Repetidas, removidas | 16 |
| Com data inválida ou invertida, separadas | 9 |
| Usadas na análise | 2.635 |

## Limites

- Os tempos são em horas corridas, não em horas úteis.
- Chamados sem prazo ou sem solução não entram no cálculo do SLA.
- Não há histórico de troca de fila nem de reabertura.
