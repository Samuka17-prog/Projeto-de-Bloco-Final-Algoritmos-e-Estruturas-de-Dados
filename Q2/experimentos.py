"""Avaliação experimental da Q2: cenários A, B, C, rede desconexa e efeito das otimizações.

Gera resultados_q2.json e resultados_q2.md.   python experimentos.py
"""
import argparse
import json
import os
import platform
import statistics
import sys
import tempfile
import time
import tracemalloc

from gerar_rede import CENARIOS, escrever_rede, gerar_conexa, gerar_desconexa
from kruskal import kruskal
from main import processar
from rede import ler_rede
from union_find import UnionFind

REPETICOES = 3


def medir_pipeline(arquivo, historico):
    """Tempo (mediana de várias execuções, sem tracemalloc) e pico de memória (uma execução)."""
    tempos, fases = [], None
    for _ in range(REPETICOES):
        t0 = time.perf_counter()
        n, m, arestas = ler_rede(arquivo)
        t1 = time.perf_counter()
        escolhidas, hist, uf = kruskal(n, arestas)
        t2 = time.perf_counter()
        texto, _, _ = processar(arquivo, historico)      # pipeline completo (inclui histórico)
        t3 = time.perf_counter()
        tempos.append(t3 - t2)
        fases = (t1 - t0, t2 - t1)
    total = statistics.median(tempos)

    tracemalloc.start()
    texto, uf, escolhidas = processar(arquivo, historico)
    pico = tracemalloc.get_traced_memory()[1]
    tracemalloc.stop()
    return total, fases, pico, uf, escolhidas


def rodar_cenario(nome, n, m, linhas, pasta, esperada_conexa):
    arquivo = os.path.join(pasta, f"rede_{nome}.txt")
    historico = os.path.join(pasta, f"historico_{nome}.txt")
    escrever_rede(arquivo, n, linhas)
    total, (t_leitura, t_kruskal), pico, uf, escolhidas = medir_pipeline(arquivo, historico)
    custo = sum(c for _, _, c in escolhidas)
    custo_todas = sum(c for _, _, c in linhas)
    return {
        "cenario": nome, "municipios": n, "conexoes": len(linhas),
        "tempo_total_s": total, "tempo_leitura_s": t_leitura, "tempo_kruskal_s": t_kruskal,
        "memoria_pico_mb": pico / 1024 / 1024,
        "selecionadas": len(escolhidas), "descartadas": len(linhas) - len(escolhidas),
        "custo_final": custo, "custo_todas": custo_todas,
        "grupos_finais": uf.grupos, "viavel": uf.grupos == 1,
    }


def comparar_otimizacoes(n, linhas):
    """Mesma entrada, 3 variantes do Union-Find (sem parar cedo, para exercitar todas as arestas)."""
    arestas = [(c, a, b) for a, b, c in linhas]
    variantes = [("compressão + rank", True, True), ("só compressão", True, False),
                 ("só rank", False, True)]
    saida = []
    for nome, comp, rank in variantes:
        tempos = []
        for _ in range(REPETICOES):
            uf = UnionFind(n, compressao=comp, por_rank=rank)
            t0 = time.perf_counter()
            esc, _, uf = kruskal(n, arestas, uf=uf, parar_cedo=False)
            tempos.append(time.perf_counter() - t0)
        saida.append({"variante": nome, "tempo_s": statistics.median(tempos),
                      "altura_maxima": uf.altura_maxima(), "custo": sum(c for _, _, c in esc)})
    return saida


def main():
    ap = argparse.ArgumentParser(description="Experimentos da Q2")
    ap.add_argument("--saida-json", default="resultados_q2.json")
    ap.add_argument("--saida-md", default="resultados_q2.md")
    args = ap.parse_args()

    resultados = []
    with tempfile.TemporaryDirectory() as pasta:
        linhas_c = None
        for nome, n, m in CENARIOS:
            print(f"Cenário {nome}: {n} municípios, {m} conexões ...", flush=True)
            linhas = gerar_conexa(n, m, seed=42)
            if nome == "C":
                linhas_c = linhas
            resultados.append(rodar_cenario(nome, n, m, linhas, pasta, True))
        print("Rede desconexa (5000 municípios, 25000 conexões) ...", flush=True)
        desc = rodar_cenario("desconexa", 5000, 25000, gerar_desconexa(5000, 25000, seed=42), pasta, False)
        print("Comparando otimizações do Union-Find (cenário C) ...", flush=True)
        otim = comparar_otimizacoes(50_000, linhas_c)

    dados = {"ambiente": {"python": sys.version.split()[0], "sistema": platform.platform(),
                          "processador": platform.processor() or platform.machine()},
             "cenarios": resultados, "desconexa": desc, "otimizacoes": otim}
    with open(args.saida_json, "w", encoding="utf-8") as f:
        json.dump(dados, f, indent=2, ensure_ascii=False)

    md = ["| Cenário | Municípios | Conexões | Tempo total (s) | Memória pico (MB) | Selecionadas | Descartadas | Custo final |",
          "|---|---|---|---|---|---|---|---|"]
    for r in resultados:
        md.append(f"| {r['cenario']} | {r['municipios']} | {r['conexoes']} | {r['tempo_total_s']:.3f} "
                  f"| {r['memoria_pico_mb']:.1f} | {r['selecionadas']} | {r['descartadas']} | {r['custo_final']} |")
    md += ["", f"Rede desconexa ({desc['municipios']} municípios, {desc['conexoes']} conexões): "
               f"viável = {desc['viavel']}, grupos finais = {desc['grupos_finais']}.", "",
           "| Union-Find | Tempo Kruskal (s) | Altura máxima |", "|---|---|---|"]
    for o in otim:
        md.append(f"| {o['variante']} | {o['tempo_s']:.3f} | {o['altura_maxima']} |")
    with open(args.saida_md, "w", encoding="utf-8") as f:
        f.write("\n".join(md) + "\n")
    print("\n" + "\n".join(md))


if __name__ == "__main__":
    main()
