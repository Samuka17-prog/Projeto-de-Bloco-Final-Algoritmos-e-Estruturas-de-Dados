import itertools
import os
import random
import tempfile
import unittest

from Q2.kruskal import kruskal
from Q2.main import processar
from Q2.rede import gerar_relatorio, grupos_isolados, ler_rede
from Q2.union_find import UnionFind

EXEMPLO = [(8, 1, 2), (5, 1, 3), (9, 2, 3), (11, 2, 4), (7, 3, 4), (12, 3, 5),
           (6, 4, 5), (10, 4, 6), (4, 5, 6), (13, 5, 7), (3, 6, 7)]   # (custo, a, b)

TEXTO_EXEMPLO = "7 11\n1 2 8\n1 3 5\n2 3 9\n2 4 11\n3 4 7\n3 5 12\n4 5 6\n4 6 10\n5 6 4\n5 7 13\n6 7 3\n"


def custo(escolhidas):
    return sum(c for _, _, c in escolhidas)


def custo_minimo_forca_bruta(n, arestas):
    """Menor custo de um subconjunto de arestas que conecta tudo (ou None)."""
    melhor = None
    for r in range(n - 1, len(arestas) + 1):
        for comb in itertools.combinations(arestas, r):
            uf = UnionFind(n)
            for c, a, b in comb:
                uf.union(a, b)
            if uf.grupos == 1:
                total = sum(c for c, _, _ in comb)
                melhor = total if melhor is None else min(melhor, total)
    return melhor


class TesteRedePequena(unittest.TestCase):
    def test_exemplo_do_enunciado(self):
        escolhidas, historico, uf = kruskal(7, EXEMPLO)
        self.assertEqual(custo(escolhidas), 33)
        self.assertEqual(len(escolhidas), 6)
        self.assertEqual(uf.grupos, 1)
        self.assertEqual(escolhidas, [(6, 7, 3), (5, 6, 4), (1, 3, 5), (4, 5, 6), (3, 4, 7), (1, 2, 8)])
        self.assertEqual([h[3] for h in historico], [6, 5, 4, 3, 2, 1])

    def test_relatorio_identico_ao_enunciado(self):
        escolhidas, _, uf = kruskal(7, EXEMPLO)
        texto = gerar_relatorio(7, 11, escolhidas, EXEMPLO, uf)
        for trecho in ["Municípios analisados: 7", "Conexões disponíveis: 11", "6 - 7 | Custo: 3",
                       "Total de conexões: 6", "Custo total: 33", "Custo de todas as conexões: 88",
                       "Economia obtida: 55", "Economia percentual: 62,50%",
                       "Situação: REDE COMPLETAMENTE CONECTADA"]:
            self.assertIn(trecho, texto)

    def test_um_unico_municipio(self):
        escolhidas, _, uf = kruskal(1, [])
        self.assertEqual(escolhidas, [])
        self.assertEqual(uf.grupos, 1)
        texto = gerar_relatorio(1, 0, escolhidas, [], uf)
        self.assertIn("REDE COMPLETAMENTE CONECTADA", texto)
        self.assertIn("Economia percentual: 0,00%", texto)

    def test_lacos_e_conexoes_duplicadas(self):
        arestas = [(1, 1, 1), (5, 1, 2), (3, 1, 2), (9, 2, 2), (4, 2, 3), (7, 3, 2)]
        escolhidas, _, uf = kruskal(3, arestas)
        self.assertEqual(custo(escolhidas), 3 + 4)           # usa a duplicata mais barata
        self.assertEqual(len(escolhidas), 2)
        self.assertEqual(uf.grupos, 1)

    def test_varias_alternativas_para_o_mesmo_municipio(self):
        arestas = [(10, 1, 2), (2, 1, 3), (8, 1, 4), (1, 3, 4), (6, 2, 3), (5, 2, 4)]
        escolhidas, _, _ = kruskal(4, arestas)
        self.assertEqual(custo(escolhidas), 1 + 2 + 5)


class TesteRedeDesconexa(unittest.TestCase):
    def test_dois_grupos_isolados(self):
        arestas = [(4, 1, 2), (7, 3, 4)]
        escolhidas, _, uf = kruskal(4, arestas)
        self.assertEqual(uf.grupos, 2)
        self.assertEqual(grupos_isolados(uf), [[1, 2], [3, 4]])
        texto = gerar_relatorio(4, 2, escolhidas, arestas, uf)
        self.assertIn("PROJETO INVIÁVEL", texto)
        self.assertIn("Grupos isolados: 2", texto)
        self.assertNotIn("REDE COMPLETAMENTE CONECTADA", texto)

    def test_municipio_totalmente_isolado(self):
        escolhidas, _, uf = kruskal(3, [(2, 1, 2)])
        self.assertEqual(grupos_isolados(uf), [[1, 2], [3]])

    def test_sem_nenhuma_conexao(self):
        _, _, uf = kruskal(5, [])
        self.assertEqual(uf.grupos, 5)
        self.assertEqual(len(grupos_isolados(uf)), 5)

    def test_consulta_de_conectividade(self):
        _, _, uf = kruskal(4, [(4, 1, 2), (7, 3, 4)])
        self.assertTrue(uf.conectados(1, 2))
        self.assertTrue(uf.conectados(4, 3))
        self.assertFalse(uf.conectados(1, 3))
        with self.assertRaises(ValueError):
            uf.conectados(1, 9)


class TesteCustosIguais(unittest.TestCase):
    def test_todos_os_custos_iguais(self):
        arestas = [(5, a, b) for a, b in itertools.combinations(range(1, 6), 2)]   # K5
        escolhidas, _, uf = kruskal(5, arestas)
        self.assertEqual(custo(escolhidas), 5 * 4)           # n-1 arestas de custo 5
        self.assertEqual(len(escolhidas), 4)
        self.assertEqual(uf.grupos, 1)

    def test_empates_parciais_resultado_deterministico(self):
        arestas = [(3, 1, 2), (3, 2, 3), (3, 1, 3), (3, 3, 4), (3, 2, 4), (9, 1, 4)]
        r1 = kruskal(4, arestas)[0]
        r2 = kruskal(4, list(reversed(arestas)))[0]
        self.assertEqual(custo(r1), 9)
        self.assertEqual(custo(r2), 9)
        self.assertEqual(r1, r2)                             # ordem de entrada não importa

    def test_contra_forca_bruta_com_muitos_empates(self):
        rng = random.Random(10)
        for _ in range(150):
            n = rng.randint(2, 6)
            m = rng.randint(1, 9)
            arestas = [(rng.randint(1, 3), rng.randint(1, n), rng.randint(1, n)) for _ in range(m)]
            esperado = custo_minimo_forca_bruta(n, arestas)
            escolhidas, _, uf = kruskal(n, arestas)
            if esperado is None:
                self.assertGreater(uf.grupos, 1)
            else:
                self.assertEqual(uf.grupos, 1)
                self.assertEqual(custo(escolhidas), esperado)


class TesteUnionFind(unittest.TestCase):
    def test_operacoes_basicas(self):
        uf = UnionFind(5)
        self.assertTrue(uf.union(1, 2))
        self.assertFalse(uf.union(2, 1))
        self.assertEqual(uf.grupos, 4)
        self.assertEqual(uf.find(1), uf.find(2))
        self.assertNotEqual(uf.find(1), uf.find(3))

    def test_rank_mantem_altura_logaritmica(self):
        n = 4096
        uf = UnionFind(n, compressao=False, por_rank=True)
        passo = 1
        while passo < n:                                     # uniões balanceadas
            for i in range(1, n + 1, 2 * passo):
                uf.union(i, i + passo)
            passo *= 2
        self.assertLessEqual(uf.altura_maxima(), 12)         # log2(4096)

    def test_sem_otimizacao_forma_cadeia_longa(self):
        n = 500
        uf = UnionFind(n, compressao=False, por_rank=False)
        for i in range(2, n + 1):                            # pior caso: cadeia n -> n-1 -> ... -> 1
            uf.pai[i] = i - 1
        self.assertEqual(uf.altura_maxima(), n - 1)

    def test_compressao_achata_o_caminho(self):
        uf = UnionFind(6, compressao=True, por_rank=False)
        uf.pai[:] = [0, 1, 1, 2, 3, 4, 5]                    # cadeia 6->5->4->3->2->1
        uf.find(6)
        self.assertEqual(uf.altura_maxima(), 1)

    def test_altura_maxima_confere_com_calculo_direto(self):
        rng = random.Random(5)
        uf = UnionFind(200, compressao=False, por_rank=False)
        for _ in range(150):
            uf.union(rng.randint(1, 200), rng.randint(1, 200))
        def prof(x):
            d = 0
            while uf.pai[x] != x:
                x, d = uf.pai[x], d + 1
            return d
        self.assertEqual(uf.altura_maxima(), max(prof(x) for x in range(1, 201)))


class TesteArquivos(unittest.TestCase):
    def setUp(self):
        self.dir = tempfile.TemporaryDirectory()

    def tearDown(self):
        self.dir.cleanup()

    def escrever(self, conteudo, nome="rede.txt"):
        caminho = os.path.join(self.dir.name, nome)
        with open(caminho, "w", encoding="utf-8") as f:
            f.write(conteudo)
        return caminho

    def test_pipeline_completo_gera_historico_e_relatorio(self):
        entrada = self.escrever(TEXTO_EXEMPLO)
        saida = os.path.join(self.dir.name, "historico.txt")
        texto, uf, escolhidas = processar(entrada, saida)
        self.assertEqual(custo(escolhidas), 33)
        self.assertIn("Custo total: 33", texto)
        with open(saida, encoding="utf-8") as f:
            hist = f.read()
        self.assertTrue(hist.startswith("Conexão: 6 - 7\nCusto: 3\nGrupos independentes restantes: 6\n"))
        self.assertTrue(hist.rstrip().endswith("Grupos independentes restantes: 1"))

    def test_pipeline_rede_inviavel(self):
        entrada = self.escrever("4 2\n1 2 4\n3 4 7\n")
        texto, uf, _ = processar(entrada, os.path.join(self.dir.name, "h.txt"))
        self.assertIn("PROJETO INVIÁVEL", texto)
        self.assertEqual(uf.grupos, 2)

    def test_leitura_ignora_linhas_em_branco(self):
        n, m, arestas = ler_rede(self.escrever("3 2\n\n1 2 5\n\n2 3 6\n\n"))
        self.assertEqual((n, m, len(arestas)), (3, 2, 2))

    def test_arquivos_malformados(self):
        casos = ["", "abc\n", "3 1\n1 2\n", "3 1\n1 9 5\n", "3 1\n1 2 0\n", "3 1\n1 2 x\n",
                 "3 2\n1 2 5\n", "0 0\n"]
        for conteudo in casos:
            with self.subTest(conteudo=conteudo):
                with self.assertRaises(ValueError):
                    ler_rede(self.escrever(conteudo))


if __name__ == "__main__":
    unittest.main()
