import argparse
import os
import random

CENARIOS = [("A", 100, 500), ("B", 5_000, 25_000), ("C", 50_000, 250_000)]


def gerar_conexa(n, m, seed=42, max_custo=1000):
    """Rede conexa: uma 'espinha' 1-2-...-n garante a conexão; o resto é aleatório."""
    rng = random.Random(seed)
    linhas = [(i, i + 1, rng.randint(1, max_custo)) for i in range(1, n)]
    while len(linhas) < m:
        linhas.append((rng.randint(1, n), rng.randint(1, n), rng.randint(1, max_custo)))
    rng.shuffle(linhas)
    return linhas


def gerar_desconexa(n, m, seed=42, max_custo=1000):
    """Rede com exatamente 2 grupos: 1..n//2 e n//2+1..n nunca se ligam."""
    rng = random.Random(seed)
    meio = n // 2
    blocos = [(1, meio), (meio + 1, n)]
    linhas = []
    for ini, fim in blocos:
        linhas += [(i, i + 1, rng.randint(1, max_custo)) for i in range(ini, fim)]
    while len(linhas) < m:
        ini, fim = rng.choice(blocos)
        linhas.append((rng.randint(ini, fim), rng.randint(ini, fim), rng.randint(1, max_custo)))
    rng.shuffle(linhas)
    return linhas


def escrever_rede(caminho, n, linhas):
    with open(caminho, "w", encoding="utf-8") as f:
        f.write(f"{n} {len(linhas)}\n")
        for a, b, c in linhas:
            f.write(f"{a} {b} {c}\n")


def main():
    ap = argparse.ArgumentParser(description="Gera rede.txt para a Q2")
    ap.add_argument("--n", type=int, default=5000, help="número de municípios")
    ap.add_argument("--m", type=int, default=25000, help="número de conexões")
    ap.add_argument("--seed", type=int, default=42)
    ap.add_argument("--max-custo", type=int, default=1000)
    ap.add_argument("--desconexa", action="store_true", help="gera rede com 2 grupos isolados")
    ap.add_argument("--saida", default="rede.txt")
    ap.add_argument("--cenarios", metavar="DIR",
                    help="gera rede_A.txt, rede_B.txt, rede_C.txt e rede_desconexa.txt em DIR")
    args = ap.parse_args()

    if args.cenarios:
        os.makedirs(args.cenarios, exist_ok=True)
        for nome, n, m in CENARIOS:
            escrever_rede(os.path.join(args.cenarios, f"rede_{nome}.txt"), n,
                          gerar_conexa(n, m, args.seed, args.max_custo))
        escrever_rede(os.path.join(args.cenarios, "rede_desconexa.txt"), 5000,
                      gerar_desconexa(5000, 25000, args.seed, args.max_custo))
        print(f"Redes geradas em {args.cenarios}/")
        return

    minimo = args.n - 2 if args.desconexa else args.n - 1
    if args.n < 2 or args.m < minimo or args.max_custo < 1:
        ap.error(f"precisa de n >= 2, m >= {minimo} e max-custo >= 1 para este tipo de rede")
    gerar = gerar_desconexa if args.desconexa else gerar_conexa
    linhas = gerar(args.n, args.m, args.seed, args.max_custo)
    escrever_rede(args.saida, args.n, linhas)
    print(f"{args.saida}: {args.n} municípios, {len(linhas)} conexões"
          + (" (desconexa)" if args.desconexa else ""))


if __name__ == "__main__":
    main()

