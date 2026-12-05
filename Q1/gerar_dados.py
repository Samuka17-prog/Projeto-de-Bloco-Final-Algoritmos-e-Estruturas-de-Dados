import argparse
import random


def gerar_id():
    return f"USR-{random.getrandbits(32):08X}"


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("--n-hist", type=int, default=2_000_000)
    ap.add_argument("--n-cons", type=int, default=500_000)
    ap.add_argument("--frac-presentes", type=float, default=0.5)
    ap.add_argument("--seed", type=int, default=42)
    args = ap.parse_args()

    random.seed(args.seed)

    historico = set()
    while len(historico) < args.n_hist:
        historico.add(gerar_id())

    with open("historico.txt", "w") as f:
        for i in historico:
            f.write(i + "\n")

    n_pres = int(args.n_cons * args.frac_presentes)
    n_aus = args.n_cons - n_pres

    presentes = random.sample(list(historico), n_pres)

    ausentes = set()
    while len(ausentes) < n_aus:
        i = gerar_id()
        if i not in historico:
            ausentes.add(i)

    consultas = presentes + list(ausentes)
    random.shuffle(consultas)

    with open("consultas.txt", "w") as f:
        for i in consultas:
            f.write(i + "\n")

    print("Arquivos gerados: historico.txt e consultas.txt")


if __name__ == "__main__":
    main()