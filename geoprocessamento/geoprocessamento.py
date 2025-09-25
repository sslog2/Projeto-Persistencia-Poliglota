from geopy.distance import geodesic
from geopy.geocoders import Nominatim
import math
import banco.db_mongo as db_mongo

def calcular_distancia(coord1, coord2):

    try:
        ponto1 = (coord1["latitude"], coord1["longitude"])
        ponto2 = (coord2["latitude"], coord2["longitude"])
        
        distancia = geodesic(ponto1, ponto2).kilometers
        return round(distancia, 2)
    except Exception as e:
        print(f"Erro ao calcular distância: {e}")
        return None

def calcular_distancia_haversine(coord1, coord2):

    try:
        lat1, lon1 = math.radians(coord1["latitude"]), math.radians(coord1["longitude"])
        lat2, lon2 = math.radians(coord2["latitude"]), math.radians(coord2["longitude"])
        
        dlat = lat2 - lat1
        dlon = lon2 - lon1
        
        a = math.sin(dlat/2)**2 + math.cos(lat1) * math.cos(lat2) * math.sin(dlon/2)**2
        c = 2 * math.asin(math.sqrt(a))
        
        raio_terra = 6371
        distancia = raio_terra * c
        
        return round(distancia, 2)
    except Exception as e:
        print(f"Erro ao calcular distância (Haversine): {e}")
        return None

def listar_locais_proximos(coordenada_referencia, raio_km, cidade=None):

    try:
        locais = db_mongo.listar_locais(cidade=cidade)
        
        locais_proximos = []
        
        for local in locais:
            coord_local = local["coordenadas"]
            distancia = calcular_distancia(coordenada_referencia, coord_local)
            
            if distancia is not None and distancia <= raio_km:
                local_com_distancia = local.copy()
                local_com_distancia["distancia_km"] = distancia
                locais_proximos.append(local_com_distancia)
        
        locais_proximos.sort(key=lambda x: x["distancia_km"])
        
        return locais_proximos
    except Exception as e:
        print(f"Erro ao listar locais próximos: {e}")
        return []

def encontrar_local_mais_proximo(coordenada_referencia, cidade=None):

    try:
        locais = db_mongo.listar_locais(cidade=cidade)
        
        if not locais:
            return None
        
        local_mais_proximo = None
        menor_distancia = float('inf')
        
        for local in locais:
            coord_local = local["coordenadas"]
            distancia = calcular_distancia(coordenada_referencia, coord_local)
            
            if distancia is not None and distancia < menor_distancia:
                menor_distancia = distancia
                local_mais_proximo = local.copy()
                local_mais_proximo["distancia_km"] = distancia
        
        return local_mais_proximo
    except Exception as e:
        print(f"Erro ao encontrar local mais próximo: {e}")
        return None

def obter_centro_geografico(locais):

    try:
        if not locais:
            return None
        
        total_lat = sum(local["coordenadas"]["latitude"] for local in locais)
        total_lon = sum(local["coordenadas"]["longitude"] for local in locais)
        
        centro_lat = total_lat / len(locais)
        centro_lon = total_lon / len(locais)
        
        return {
            "latitude": round(centro_lat, 6),
            "longitude": round(centro_lon, 6)
        }
    except Exception as e:
        print(f"Erro ao calcular centro geográfico: {e}")
        return None

def calcular_bounding_box(locais):

    try:
        if not locais:
            return None
        
        latitudes = [local["coordenadas"]["latitude"] for local in locais]
        longitudes = [local["coordenadas"]["longitude"] for local in locais]
        
        return {
            "min_lat": min(latitudes),
            "max_lat": max(latitudes),
            "min_lon": min(longitudes),
            "max_lon": max(longitudes)
        }
    except Exception as e:
        print(f"Erro ao calcular bounding box: {e}")
        return None

def analisar_distribuicao_geografica(cidade=None):

    try:
        locais = db_mongo.listar_locais(cidade=cidade)
        
        if len(locais) < 2:
            return {"erro": "Necessário pelo menos 2 locais para análise"}
        
        centro = obter_centro_geografico(locais)
        bounding_box = calcular_bounding_box(locais)
        
        distancias_centro = []
        for local in locais:
            distancia = calcular_distancia(centro, local["coordenadas"])
            if distancia is not None:
                distancias_centro.append(distancia)
        
        if distancias_centro:
            distancia_media = sum(distancias_centro) / len(distancias_centro)
            distancia_max = max(distancias_centro)
            distancia_min = min(distancias_centro)
        else:
            distancia_media = distancia_max = distancia_min = 0
        
        return {
            "total_locais": len(locais),
            "centro_geografico": centro,
            "bounding_box": bounding_box,
            "estatisticas_distancia": {
                "media_km": round(distancia_media, 2),
                "maxima_km": round(distancia_max, 2),
                "minima_km": round(distancia_min, 2)
            }
        }
    except Exception as e:
        print(f"Erro ao analisar distribuição geográfica: {e}")
        return {"erro": str(e)}

def obter_coordenadas_por_endereco(endereco):

    try:
        
        geolocator = Nominatim(user_agent="projeto_poliglota")
        location = geolocator.geocode(endereco)
        
        if location:
            return {
                "latitude": location.latitude,
                "longitude": location.longitude
            }
        else:
            return None
    except Exception as e:
        print(f"Erro ao geocodificar endereço: {e}")
        return None

def obter_endereco_por_coordenadas(coordenadas):

    try:
        
        geolocator = Nominatim(user_agent="projeto_poliglota")
        location = geolocator.reverse(f"{coordenadas['latitude']}, {coordenadas['longitude']}")
        
        if location:
            return location.address
        else:
            return None
    except Exception as e:
        print(f"Erro ao obter endereço: {e}")
        return None

def validar_coordenadas(latitude, longitude):

    try:
        lat = float(latitude)
        lon = float(longitude)
        
        return -90 <= lat <= 90 and -180 <= lon <= 180
    except (ValueError, TypeError):
        return False
