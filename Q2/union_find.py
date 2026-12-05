class UnionFind:
    def __init__(self, n, compressao=True, por_rank=True):
        self.n = n
        self.pai = list(range(n + 1))      # municípios numerados de 1 a n
        self.rank = [0] * (n + 1)
        self.grupos = n                    # grupos independentes no momento
        self.compressao = compressao
        self.por_rank = por_rank

    def find(self, x):
        """Devolve o representante (raiz) do grupo de x."""
        raiz = x
        while self.pai[raiz] != raiz:
            raiz = self.pai[raiz]
        if self.compressao:
            while self.pai[x] != raiz:
                self.pai[x], x = raiz, self.pai[x]
        return raiz

    def union(self, a, b):
        """Une os grupos de a e b. Devolve False se já estavam no mesmo grupo."""
        ra, rb = self.find(a), self.find(b)
        if ra == rb:
            return False
        if self.por_rank:
            if self.rank[ra] < self.rank[rb]:
                ra, rb = rb, ra
            self.pai[rb] = ra
            if self.rank[ra] == self.rank[rb]:
                self.rank[ra] += 1
        else:
            self.pai[rb] = ra
        self.grupos -= 1
        return True

    def conectados(self, a, b):
        """RF10: a e b estão no mesmo grupo (considerando só as uniões feitas)?"""
        for x in (a, b):
            if not 1 <= x <= self.n:
                raise ValueError(f"município {x} fora do intervalo 1..{self.n}")
        return self.find(a) == self.find(b)

    def altura_maxima(self):
        """Maior profundidade de um nó até sua raiz (sem alterar a estrutura)."""
        profundidade = [-1] * (self.n + 1)
        maior = 0
        for inicio in range(1, self.n + 1):
            caminho = []
            x = inicio
            while profundidade[x] == -1 and self.pai[x] != x:
                caminho.append(x)
                x = self.pai[x]
            if profundidade[x] == -1:          # chegou a uma raiz ainda não marcada
                profundidade[x] = 0
            d = profundidade[x]
            for no in reversed(caminho):
                d += 1
                profundidade[no] = d
            if caminho:
                maior = max(maior, profundidade[caminho[0]])
        return maior
