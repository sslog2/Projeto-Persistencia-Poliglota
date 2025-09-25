import os
from pymongo import MongoClient
from datetime import datetime
import json
from bson import ObjectId

MONGO_URI = os.getenv('MONGO_URI', 'mongodb://localhost:27017/')
DB_NAME = "poliglota"
COLLECTION_NAME = "locais"

def conectar():
    try:
        client = MongoClient(MONGO_URI)
        db = client[DB_NAME]
        return db[COLLECTION_NAME]
    except Exception as e:
        print(f"Erro ao conectar ao MongoDB: {e}")
        return None

def testar_conexao():
    try:
        client = MongoClient(MONGO_URI, serverSelectionTimeoutMS=5000)
        client.server_info()
        return True
    except Exception:
        return False

def inserir_local(nome_local, cidade, coordenadas, descricao="", categoria="Geral", endereco=""):

    collection = conectar()
    if collection is None:
        return None
    
    filtro_duplicata = {
        "nome_local": nome_local,
        "cidade": cidade,
        "coordenadas.latitude": float(coordenadas["latitude"]),
        "coordenadas.longitude": float(coordenadas["longitude"])
    }
    
    local_existente = collection.find_one(filtro_duplicata)
    if local_existente:
        return "DUPLICADO"
    
    documento = {
        "nome_local": nome_local,
        "cidade": cidade,
        "coordenadas": {
            "latitude": float(coordenadas["latitude"]),
            "longitude": float(coordenadas["longitude"])
        },
        "descricao": descricao,
        "categoria": categoria,
        "endereco": endereco,
        "data_cadastro": datetime.now()
    }
    
    try:
        resultado = collection.insert_one(documento)
        return str(resultado.inserted_id)
    except Exception as e:
        print(f"Erro ao inserir local: {e}")
        return None

def listar_locais(cidade=None, categoria=None):
    collection = conectar()
    if collection is None:
        return []
    
    filtro = {}
    if cidade:
        filtro["cidade"] = {"$regex": cidade, "$options": "i"}
    if categoria:
        filtro["categoria"] = categoria
    
    try:
        locais = list(collection.find(filtro))
        for local in locais:
            local["_id"] = str(local["_id"])
        return locais
    except Exception as e:
        print(f"Erro ao listar locais: {e}")
        return []

def buscar_locais_por_nome(nome):
    collection = conectar()
    if collection is None:
        return []
    
    try:
        locais = list(collection.find({
            "nome_local": {"$regex": nome, "$options": "i"}
        }))
        
        for local in locais:
            local["_id"] = str(local["_id"])
        return locais
    except Exception as e:
        print(f"Erro ao buscar locais: {e}")
        return []

def obter_coordenadas_por_cidade(cidade):
    collection = conectar()
    if collection is None:
        return []
    
    try:
        locais = list(collection.find(
            {"cidade": {"$regex": cidade, "$options": "i"}},
            {"nome_local": 1, "coordenadas": 1, "categoria": 1}
        ))
        
        coordenadas = []
        for local in locais:
            coordenadas.append({
                "nome": local["nome_local"],
                "latitude": local["coordenadas"]["latitude"],
                "longitude": local["coordenadas"]["longitude"],
                "categoria": local.get("categoria", "Geral")
            })
        
        return coordenadas
    except Exception as e:
        print(f"Erro ao obter coordenadas: {e}")
        return []

def obter_local_por_id(local_id):
    collection = conectar()
    if collection is None:
        return None
    
    try:
        local = collection.find_one({"_id": ObjectId(local_id)})
        if local:
            local["_id"] = str(local["_id"])
        return local
    except Exception as e:
        print(f"Erro ao obter local: {e}")
        return None

def atualizar_local(local_id, dados_atualizacao):
    collection = conectar()
    if collection is None:
        return False
    
    try:
        resultado = collection.update_one(
            {"_id": ObjectId(local_id)},
            {"$set": dados_atualizacao}
        )
        return resultado.modified_count > 0
    except Exception as e:
        print(f"Erro ao atualizar local: {e}")
        return False

def deletar_local(local_id):
    collection = conectar()
    if collection is None:
        return False
    
    try:
        resultado = collection.delete_one({"_id": ObjectId(local_id)})
        return resultado.deleted_count > 0
    except Exception as e:
        print(f"Erro ao deletar local: {e}")
        return False

def inicializar_dados_exemplo():
    locais_exemplo = [
        {
            "nome_local": "Praça da Independência",
            "cidade": "João Pessoa",
            "coordenadas": {"latitude": -7.11532, "longitude": -34.861},
            "descricao": "Ponto turístico central da cidade.",
            "categoria": "Turístico",
            "endereco": "Centro, João Pessoa - PB"
        },
        {
            "nome_local": "Estação Cabo Branco",
            "cidade": "João Pessoa",
            "coordenadas": {"latitude": -7.1475, "longitude": -34.7984},
            "descricao": "Centro de ciência, cultura e artes.",
            "categoria": "Cultural",
            "endereco": "Altiplano Cabo Branco, João Pessoa - PB"
        },
        {
            "nome_local": "Museu de Arte de São Paulo",
            "cidade": "São Paulo",
            "coordenadas": {"latitude": -23.5614, "longitude": -46.6558},
            "descricao": "MASP - Importante museu de arte.",
            "categoria": "Cultural",
            "endereco": "Av. Paulista, 1578 - Bela Vista, São Paulo - SP"
        },
        {
            "nome_local": "Cristo Redentor",
            "cidade": "Rio de Janeiro",
            "coordenadas": {"latitude": -22.9519, "longitude": -43.2105},
            "descricao": "Estátua do Cristo Redentor no Corcovado.",
            "categoria": "Turístico",
            "endereco": "Parque Nacional da Tijuca, Rio de Janeiro - RJ"
        },
        {
            "nome_local": "Mercado Central",
            "cidade": "Campina Grande",
            "coordenadas": {"latitude": -7.2177, "longitude": -35.8811},
            "descricao": "Principal mercado da cidade.",
            "categoria": "Comercial",
            "endereco": "Centro, Campina Grande - PB"
        }
    ]
    
    for local in locais_exemplo:
        inserir_local(
            local["nome_local"],
            local["cidade"],
            local["coordenadas"],
            local["descricao"],
            local["categoria"],
            local["endereco"]
        )

def obter_estatisticas():
    collection = conectar()
    if collection is None:
        return {}
    
    try:
        total_locais = collection.count_documents({})
        
        pipeline_cidades = [
            {"$group": {"_id": "$cidade", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        locais_por_cidade = list(collection.aggregate(pipeline_cidades))
        
        pipeline_categorias = [
            {"$group": {"_id": "$categoria", "count": {"$sum": 1}}},
            {"$sort": {"count": -1}}
        ]
        locais_por_categoria = list(collection.aggregate(pipeline_categorias))
        
        return {
            "total_locais": total_locais,
            "locais_por_cidade": locais_por_cidade,
            "locais_por_categoria": locais_por_categoria
        }
    except Exception as e:
        print(f"Erro ao obter estatísticas: {e}")
        return {}

def remover_local(local_id):
    collection = conectar()
    if collection is None:
        return False
    
    try:
        resultado = collection.delete_one({"_id": ObjectId(local_id)})
        return resultado.deleted_count > 0
    except Exception as e:
        print(f"Erro ao remover local: {e}")
        return False

def limpar_duplicatas():
    """Remove locais duplicados, mantendo apenas o mais antigo"""
    collection = conectar()
    if collection is None:
        return 0
    
    try:
        pipeline = [
            {
                "$group": {
                    "_id": {
                        "nome_local": "$nome_local",
                        "cidade": "$cidade",
                        "latitude": "$coordenadas.latitude",
                        "longitude": "$coordenadas.longitude"
                    },
                    "ids": {"$push": "$_id"},
                    "count": {"$sum": 1}
                }
            },
            {
                "$match": {"count": {"$gt": 1}}
            }
        ]
        
        duplicatas = list(collection.aggregate(pipeline))
        removidos = 0
        
        for grupo in duplicatas:
            # Manter o primeiro (mais antigo) e remover os outros
            ids_para_remover = grupo["ids"][1:]
            for id_remover in ids_para_remover:
                collection.delete_one({"_id": id_remover})
                removidos += 1
        
        return removidos
    except Exception as e:
        print(f"Erro ao limpar duplicatas: {e}")
        return 0

def exportar_dados_json():
    collection = conectar()
    if collection is None:
        return None
    
    try:
        locais = list(collection.find({}))
        
        for local in locais:
            local["_id"] = str(local["_id"])
            if "data_cadastro" in local:
                local["data_cadastro"] = local["data_cadastro"].isoformat()
        
        return locais
    except Exception as e:
        print(f"Erro ao exportar dados: {e}")
        return None

def verificar_estrutura_dados():
    """Verifica a estrutura dos dados no MongoDB"""
    collection = conectar()
    if collection is None:
        return None
    
    try:
        amostra = list(collection.find({}).limit(3))
        
        info = {
            "total_documentos": collection.count_documents({}),
            "amostra_dados": [],
            "campos_encontrados": set()
        }
        
        for doc in amostra:
            doc["_id"] = str(doc["_id"])
            if "data_cadastro" in doc:
                doc["data_cadastro"] = doc["data_cadastro"].isoformat()
            
            info["amostra_dados"].append(doc)
            
            info["campos_encontrados"].update(doc.keys())
        
        info["campos_encontrados"] = list(info["campos_encontrados"])
        
        return info
    except Exception as e:
        print(f"Erro ao verificar estrutura: {e}")
        return None
