| Cenário | Municípios | Conexões | Tempo total (s) | Memória pico (MB) | Selecionadas | Descartadas | Custo final |
|---|---|---|---|---|---|---|---|
| A | 100 | 500 | 0.001 | 0.2 | 99 | 401 | 11831 |
| B | 5000 | 25000 | 0.039 | 5.0 | 4999 | 20001 | 599658 |
| C | 50000 | 250000 | 0.557 | 53.0 | 49999 | 200001 | 5930634 |

Rede desconexa (5000 municípios, 25000 conexões): viável = False, grupos finais = 2.

| Union-Find | Tempo Kruskal (s) | Altura máxima |
|---|---|---|
| compressão + rank | 0.386 | 2 |
| só compressão | 0.436 | 3 |
| só rank | 0.379 | 7 |
