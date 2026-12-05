# Projeto Final — Algoritmos e Estruturas de Dados

## Q2 — Operação Conecta Brasil (Kruskal + Union-Find)

Rede de menor custo entre municípios: algoritmo de Kruskal com um Union-Find implementado do zero
(compressão de caminho e união por rank). Relatório técnico: `relatorio/Relatorio_Tecnico_Q2.pdf`.

**Requisitos:** Python 3.9+, sem bibliotecas externas. Rode os comandos de dentro da pasta `Q2/`.

### Arquivos
| Arquivo | Função |
|---|---|
| `union_find.py` | Union-Find próprio: `find`, `union`, `conectados`, compressão e rank |
| `kruskal.py` | Seleção das conexões |
| `rede.py` | Leitura de `rede.txt`, `historico.txt`, grupos isolados e relatório financeiro |
| `main.py` | Pipeline completo e consultas de conectividade (RF10) |
| `gerar_rede.py` | Gera redes conexas e desconexas |
| `experimentos.py` | Cenários A, B, C, rede desconexa e efeito das otimizações |
| `test_rede.py` | Testes automatizados (21) |
| `rede_exemplo.txt` | Exemplo do enunciado |

### Como executar
```bash
cd Q2
python main.py --entrada rede_exemplo.txt                   # esperado: custo total 33
python gerar_rede.py --cenarios dados/                      # rede_A, rede_B, rede_C e rede_desconexa
python main.py --entrada dados/rede_B.txt
python main.py --entrada dados/rede_desconexa.txt           # PROJETO INVIÁVEL + grupos isolados
python main.py --entrada rede_exemplo.txt --conectados 1 7  # consulta de conectividade
python experimentos.py                                      # gera resultados_q2.md e .json
python -m unittest -v                                       # testes (pytest também funciona)
```
Rede personalizada: `python gerar_rede.py --n 1000 --m 5000 --seed 3 --saida rede.txt`
(`--desconexa` gera uma rede com dois grupos isolados).

Saídas do `main.py`: relatório na tela e em `relatorio.txt`; evolução da conectividade em `historico.txt`.
Opções: `--entrada`, `--historico`, `--relatorio`, `--completo` (lista todos os municípios dos grupos isolados).

### Testes cobertos
Rede pequena (exemplo do enunciado, um município só, laços e duplicadas), rede desconexa (grupos isolados,
município isolado, sem conexões), custos iguais (inclusive conferido por força bruta em redes minúsculas),
Union-Find (rank, compressão, altura) e leitura de arquivos (formato, linhas em branco, erros).
