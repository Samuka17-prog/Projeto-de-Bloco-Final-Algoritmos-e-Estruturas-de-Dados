import argparse
import time
from bloom import BloomFilter
from sql import carregar_sqlite, existe


def carregar_historico(caminho, bloom):
    inicio = time.perf_counter()
    total = 0
    with open(caminho, "r", encoding="utf-8") as f:
        for linha in f:
            ident = linha.strip()
            if ident:
                bloom.add(ident)
                total += 1
    return total, time.perf_counter() - inicio


def processar_consultas(caminho_consultas, bloom, conn, saida):
    cont = {"consultas": 0, "dispensadas": 0, "definitivas": 0,
            "encontrados": 0, "falsos_alarmes": 0}
    inicio = time.perf_counter()
    with open(caminho_consultas, "r", encoding="utf-8") as f, \
         open(saida, "w", encoding="utf-8") as out:
        for linha in f:
            ident = linha.strip()
            if not ident:
                continue
            cont["consultas"] += 1
            out.write(ident + "\n")
            if not bloom.contains(ident):
                cont["dispensadas"] += 1
                out.write("Classificação: DEFINITIVAMENTE_DESCONHECIDO\n")
                out.write("Verificação definitiva: DISPENSADA\n\n")
            else:
                cont["definitivas"] += 1
                out.write("Classificação: POSSIVELMENTE_CONHECIDO\n")
                if existe(conn, ident):
                    cont["encontrados"] += 1
                    out.write("Verificação definitiva: ENCONTRADO\n\n")
                else:
                    cont["falsos_alarmes"] += 1
                    out.write("Verificação definitiva: NÃO_ENCONTRADO\n\n")
    cont["tempo"] = time.perf_counter() - inicio
    return cont


def main():
    ap = argparse.ArgumentParser(description="Operação Sentinela - Filtro de Bloom")
    ap.add_argument("--historico", default="historico.txt")
    ap.add_argument("--consultas", default="consultas.txt")
    ap.add_argument("--saida", default="saida.txt")
    ap.add_argument("--db", default="historico.db")
    ap.add_argument("--n", type=int, default=2_000_000,
                    help="quantidade esperada de registros")
    ap.add_argument("--p", type=float, default=0.001,
                    help="taxa desejada de alarmes falsos (ex.: 0.05, 0.01, 0.001)")
    args = ap.parse_args()

    bloom = BloomFilter(n=args.n, p=args.p)
    total, t_bloom = carregar_historico(args.historico, bloom)
    conn, t_sql = carregar_sqlite(args.historico, args.db)

    r = processar_consultas(args.consultas, bloom, conn, args.saida)
    conn.close()

    desconhecidos = r["dispensadas"] + r["falsos_alarmes"]
    taxa = r["falsos_alarmes"] / desconhecidos if desconhecidos else 0

    print("=== RELATÓRIO DE EXECUÇÃO ===")
    print(f"p desejado: {args.p} | n: {args.n} | m: {bloom.m} bits | k: {bloom.k}")
    print(f"Registros inseridos no filtro: {total}")
    print(f"Memória do filtro: {bloom.memoria_bytes()/1024/1024:.2f} MB")
    print(f"Tempo carga Bloom: {t_bloom:.2f}s | carga SQLite: {t_sql:.2f}s")
    print(f"Tempo das consultas: {r['tempo']:.2f}s")
    print(f"Consultas processadas: {r['consultas']}")
    print(f"Dispensadas: {r['dispensadas']}")
    print(f"Verificações definitivas: {r['definitivas']}")
    print(f"  Encontradas: {r['encontrados']}")
    print(f"Alarmes falsos: {r['falsos_alarmes']}")
    print(f"Taxa observada: {taxa:.4%}")


if __name__ == "__main__":
    main()