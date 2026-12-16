# Cenários do Planner

Na pasta `backend/app`, execute `uv run --frozen python -m scripts.playground < tests/manual/planner.txt`. Cada execução envia sete pedidos independentes ao modelo configurado e pode gerar custos.

As entradas foram reconstruídas a partir dos resumos em `backend/to_fix_planner.txt`. A segunda rodada usou as mesmas entradas após o ajuste das instruções de seleção de tarefas e hospedagem.

| Cenário | Primeira rodada | Segunda rodada |
| --- | --- | --- |
| Barcelona | 5,08 s. Cinco tarefas e BRL, mas hospedagem nula. | 3,52 s. Mesmo resultado, com descrições em inglês. |
| Japão | 2,62 s. Pediu origem e ida, mas incluiu pesquisa de destino. | 1,81 s. Pediu origem e ida, apenas voos. |
| Paris | 2,87 s. Apenas hotéis. | 2,28 s. Incluiu pesquisa de destino além dos hotéis. |
| Lisboa | 2,56 s. Pediu orçamento e moeda sem necessidade. | 2,49 s. Apenas voo de ida, mas registrou 1010-10-10 em vez de 2027-10-10. A descrição manteve a data correta. |
| Londres | 2,66 s. Preservou as datas e pediu correção. | 1,82 s. Mesmo resultado. As datas conflitantes ainda aparecem como ausentes. |
| Osaka | 2,22 s. Pediu orçamento e moeda sem necessidade. | 2,27 s. Apenas pesquisa de destino. |
| API em Go | 1,92 s. Sem tarefas, mas pediu esclarecimento de viagem. | 1,84 s. Mesmo resultado. O pedido fora de escopo ainda é tratado como incompleto. |

Os tempos são de execuções individuais do playground. O primeiro pedido também inclui a importação do agente.
