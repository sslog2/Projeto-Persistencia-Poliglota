import sqlite3
import os

DB_PATH = os.path.join("/app/data" if os.path.exists("/app/data") else ".", "projeto_persistencia_poliglota.sqlite3")

def conectar():
    conn = sqlite3.connect(DB_PATH)
    criar_tabelas_se_nao_existirem(conn)
    return conn

def criar_tabelas_se_nao_existirem(conn):
    cursor = conn.cursor()
    
    cursor.execute("""
        SELECT name FROM sqlite_master 
        WHERE type='table' AND name='estados'
    """)
    
    if not cursor.fetchone():
        criar_tabelas_com_conexao(conn)

def criar_tabelas():
    conn = conectar()
    criar_tabelas_com_conexao(conn)
    conn.close()

def criar_tabelas_com_conexao(conn):
    cursor = conn.cursor()
    
def criar_tabelas_com_conexao(conn):
    cursor = conn.cursor()
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS estados (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL UNIQUE,
            sigla TEXT NOT NULL UNIQUE,
            regiao TEXT NOT NULL
        )
    ''')
    
    cursor.execute('''
        CREATE TABLE IF NOT EXISTS cidades (
            id INTEGER PRIMARY KEY AUTOINCREMENT,
            nome TEXT NOT NULL,
            estado_id INTEGER NOT NULL,
            populacao INTEGER,
            FOREIGN KEY (estado_id) REFERENCES estados (id)
        )
    ''')
    
    conn.commit()

def inserir_estado(nome, sigla, regiao):
    conn = conectar()
    cursor = conn.cursor()
    
    try:
        cursor.execute('''
            INSERT INTO estados (nome, sigla, regiao)
            VALUES (?, ?, ?)
        ''', (nome, sigla, regiao))
        conn.commit()
        estado_id = cursor.lastrowid
        conn.close()
        return estado_id
    except sqlite3.IntegrityError:
        conn.close()
        return None

def inserir_cidade(nome, estado_id, populacao=None):
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
        INSERT INTO cidades (nome, estado_id, populacao)
        VALUES (?, ?, ?)
    ''', (nome, estado_id, populacao))
    
    conn.commit()
    cidade_id = cursor.lastrowid
    conn.close()
    return cidade_id

def listar_estados():
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('SELECT id, nome, sigla, regiao FROM estados ORDER BY nome')
    estados = cursor.fetchall()
    conn.close()
    
    return estados

def listar_cidades(estado_id=None):
    conn = conectar()
    cursor = conn.cursor()
    
    if estado_id:
        cursor.execute('''
            SELECT c.id, c.nome, c.populacao, e.nome as estado_nome, e.sigla
            FROM cidades c
            JOIN estados e ON c.estado_id = e.id
            WHERE c.estado_id = ?
            ORDER BY c.nome
        ''', (estado_id,))
    else:
        cursor.execute('''
            SELECT c.id, c.nome, c.populacao, e.nome as estado_nome, e.sigla
            FROM cidades c
            JOIN estados e ON c.estado_id = e.id
            ORDER BY c.nome
        ''')
    
    cidades = cursor.fetchall()
    conn.close()
    
    return cidades

def buscar_cidade_por_nome(nome_cidade):
    conn = conectar()
    cursor = conn.cursor()
    
    cursor.execute('''
        SELECT c.id, c.nome, c.populacao, e.nome as estado_nome, e.sigla
        FROM cidades c
        JOIN estados e ON c.estado_id = e.id
        WHERE c.nome LIKE ?
    ''', (f'%{nome_cidade}%',))
    
    cidades = cursor.fetchall()
    conn.close()
    
    return cidades

def inicializar_dados_exemplo():
    criar_tabelas()
    
    conn = conectar()
    cursor = conn.cursor()
    cursor.execute('SELECT COUNT(*) FROM estados')
    if cursor.fetchone()[0] > 0:
        conn.close()
        return
    conn.close()
    
    estados_exemplo = [
        ('Paraíba', 'PB', 'Nordeste'),
        ('São Paulo', 'SP', 'Sudeste'),
        ('Rio de Janeiro', 'RJ', 'Sudeste'),
        ('Ceará', 'CE', 'Nordeste'),
        ('Pernambuco', 'PE', 'Nordeste')
    ]
    
    for nome, sigla, regiao in estados_exemplo:
        inserir_estado(nome, sigla, regiao)
    
    cidades_exemplo = [
        ('João Pessoa', 1, 817511),
        ('Campina Grande', 1, 407472),
        ('São Paulo', 2, 12325232),
        ('Campinas', 2, 1213792),
        ('Rio de Janeiro', 3, 6748000),
        ('Niterói', 3, 515317),
        ('Fortaleza', 4, 2703391),
        ('Recife', 5, 1653461)
    ]
    
    for nome, estado_id, populacao in cidades_exemplo:
        inserir_cidade(nome, estado_id, populacao)
