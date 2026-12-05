import argparse

from kruskal import kruskal
from rede import escrever_historico, gerar_relatorio, ler_rede


def processar(entrada, historico_saida="historico.txt", completo=False, limite_linhas=None):
    """Roda o pipeline completo. Devolve (texto_do_relatorio, uf, escolhidas)."""
    n, m, arestas = ler_rede(entrada)
    escolhidas, historico, uf = kruskal(n, arestas)
    escrever_historico(historico, historico_saida)
    texto = gerar_relatorio(n, m, escolhidas, arestas, uf,
                            completo=completo, limite_linhas=limite_linhas)
    return texto, uf, escolhidas


def main():
    ap = argparse.ArgumentParser(description="Operação Conecta Brasil - Kruskal + Union-Find")
    ap.add_argument("--entrada", default="rede.txt")
    ap.add_argument("--historico", default="historico.txt", help="arquivo de saída do histórico (RF07)")
    ap.add_argument("--relatorio", default="relatorio.txt", help="arquivo de saída do relatório")
    ap.add_argument("--completo", action="store_true", help="lista todos os municípios dos grupos isolados")
    ap.add_argument("--conectados", nargs=2, type=int, action="append", metavar=("A", "B"),
                    help="consulta se dois municípios estão conectados (pode repetir)")
    args = ap.parse_args()

    try:
        texto, uf, escolhidas = processar(args.entrada, args.historico, args.completo)
    except (ValueError, FileNotFoundError) as erro:
        ap.error(str(erro))

    with open(args.relatorio, "w", encoding="utf-8") as f:     # relatório completo
        f.write(texto + "\n")
    LIMITE_TELA = 100
    if len(escolhidas) > LIMITE_TELA:                          # tela: versão resumida
        linhas = texto.split("\n")
        inicio_lista = 4                                       # após o cabeçalho
        fim_lista = inicio_lista + len(escolhidas)
        print("\n".join(linhas[:inicio_lista + LIMITE_TELA]))
        print(f"... (+{len(escolhidas) - LIMITE_TELA} conexões; lista completa em {args.relatorio})")
        print("\n".join(linhas[fim_lista:]))
    else:
        print(texto)

    for a, b in args.conectados or []:
        try:
            estado = "CONECTADOS" if uf.conectados(a, b) else "NÃO CONECTADOS"
        except ValueError as erro:
            estado = f"ERRO ({erro})"
        print(f"Municípios {a} e {b}: {estado}")


if __name__ == "__main__":
    main()
