def ler_rede(caminho):
    """RF01/RF02: lê rede.txt linha a linha. Devolve (n, m, arestas). """
    with open(caminho, "r", encoding="utf-8-sig") as f:
        cabecalho = f.readline().split()
        if len(cabecalho) != 2:
            raise ValueError("linha 1: esperado 'N M'")
        try:
            n, m = int(cabecalho[0]), int(cabecalho[1])
        except ValueError:
            raise ValueError("linha 1: N e M devem ser inteiros")
        if n < 1 or m < 0:
            raise ValueError("linha 1: N deve ser >= 1 e M >= 0")
        arestas = []
        for numero, linha in enumerate(f, start=2):
            if not linha.strip():
                continue
            partes = linha.split()
            if len(partes) != 3:
                raise ValueError(f"linha {numero}: esperado 'A B C'")
            try:
                a, b, c = int(partes[0]), int(partes[1]), int(partes[2])
            except ValueError:
                raise ValueError(f"linha {numero}: A, B e C devem ser inteiros")
            if not (1 <= a <= n and 1 <= b <= n):
                raise ValueError(f"linha {numero}: município fora do intervalo 1..{n}")
            if c <= 0:
                raise ValueError(f"linha {numero}: o custo deve ser inteiro positivo")
            arestas.append((c, a, b))
    if len(arestas) != m:
        raise ValueError(f"o cabeçalho declara {m} conexões, mas o arquivo tem {len(arestas)}")
    return n, m, arestas


def escrever_historico(historico, caminho="historico.txt"):
    """RF07: uma entrada por conexão selecionada."""
    with open(caminho, "w", encoding="utf-8") as f:
        for a, b, custo, grupos in historico:
            f.write(f"Conexão: {a} - {b}\n"
                    f"Custo: {custo}\n"
                    f"Grupos independentes restantes: {grupos}\n\n")


def grupos_isolados(uf):
    """RF08: devolve os grupos de municípios (listas ordenadas), ordenados pelo menor membro."""
    grupos = {}
    for cidade in range(1, uf.n + 1):
        grupos.setdefault(uf.find(cidade), []).append(cidade)
    return sorted(grupos.values(), key=lambda g: g[0])


def _percentual(parte, total):
    valor = (parte / total * 100) if total else 0.0
    return f"{valor:.2f}".replace(".", ",")


def _lista_curta(cidades, completo, limite=20):
    if completo or len(cidades) <= limite:
        return ", ".join(map(str, cidades))
    return ", ".join(map(str, cidades[:limite])) + f", ... (+{len(cidades) - limite} municípios)"


def gerar_relatorio(n, m, escolhidas, arestas, uf, completo=False, limite_linhas=None):
    """RF08/RF09: texto do relatório (rede viável ou projeto inviável)."""
    custo_total = sum(c for _, _, c in escolhidas)
    linhas = [
        "=== CONECTA BRASIL ===",
        f"Municípios analisados: {n}",
        f"Conexões disponíveis: {m}",
        "Conexões selecionadas:",
    ]
    mostrar = escolhidas if limite_linhas is None else escolhidas[:limite_linhas]
    for a, b, c in mostrar:
        linhas.append(f"{a} - {b} | Custo: {c}")
    if len(mostrar) < len(escolhidas):
        linhas.append(f"... (+{len(escolhidas) - len(mostrar)} conexões; lista completa em historico.txt)")
    linhas.append("----------------------------")
    linhas.append(f"Total de conexões: {len(escolhidas)}")

    if uf.grupos == 1:
        custo_todas = sum(c for c, _, _ in arestas)
        economia = custo_todas - custo_total
        linhas += [
            f"Custo total: {custo_total}",
            f"Custo de todas as conexões: {custo_todas}",
            f"Economia obtida: {economia}",
            f"Economia percentual: {_percentual(economia, custo_todas)}%",
            "Situação: REDE COMPLETAMENTE CONECTADA",
        ]
    else:
        grupos = grupos_isolados(uf)
        linhas += [
            f"Custo parcial (cada grupo ligado internamente): {custo_total}",
            "Situação: PROJETO INVIÁVEL",
            "Não existe conjunto de conexões capaz de interligar todos os municípios.",
            f"Grupos isolados: {len(grupos)}",
        ]
        for i, g in enumerate(grupos, start=1):
            linhas.append(f"  Grupo {i} ({len(g)} municípios): {_lista_curta(g, completo)}")
    return "\n".join(linhas)
