import sqlite3
import time


def carregar_sqlite(caminho_txt, caminho_db="historico.db", lote=100_000):
    inicio = time.perf_counter()
    conn = sqlite3.connect(caminho_db)
    conn.execute("DROP TABLE IF EXISTS historico")
    conn.execute("CREATE TABLE historico (id TEXT)")
    buffer = []
    with open(caminho_txt, "r", encoding="utf-8") as f:
        for linha in f:
            ident = linha.strip()
            if ident:
                buffer.append((ident,))
                if len(buffer) >= lote:
                    conn.executemany("INSERT INTO historico VALUES (?)", buffer)
                    buffer.clear()
    if buffer:
        conn.executemany("INSERT INTO historico VALUES (?)", buffer)
    conn.commit()
    conn.execute("CREATE UNIQUE INDEX idx_id ON historico(id)")
    conn.commit()
    return conn, time.perf_counter() - inicio


def existe(conn, ident):
    return conn.execute(
        "SELECT 1 FROM historico WHERE id = ?", (ident,)
    ).fetchone() is not None