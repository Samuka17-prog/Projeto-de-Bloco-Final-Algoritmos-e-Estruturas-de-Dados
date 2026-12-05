from union_find import UnionFind


def kruskal(n, arestas, uf=None, parar_cedo=True):
    if uf is None:
        uf = UnionFind(n)
    escolhidas, historico = [], []
    for custo, a, b in sorted(arestas):
        if parar_cedo and uf.grupos == 1:
            break
        if uf.union(a, b):             # laços e conexões redundantes dão False
            escolhidas.append((a, b, custo))
            historico.append((a, b, custo, uf.grupos))
    return escolhidas, historico, uf
