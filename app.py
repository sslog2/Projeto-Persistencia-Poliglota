import streamlit as st
import pandas as pd
import folium
from streamlit_folium import st_folium
import plotly.express as px
import plotly.graph_objects as go

import banco.db_sqlite as db_sqlite
import banco.db_mongo as db_mongo
import geoprocessamento.geoprocessamento as geoprocessamento

st.set_page_config(
    page_title="Persistência Poliglota - SQLite + MongoDB",
    page_icon="🗺️",
    layout="wide",
    initial_sidebar_state="expanded"
)

def inicializar_dados():
    if st.sidebar.button("🔄 Inicializar Dados de Exemplo"):
        with st.spinner("Inicializando dados..."):
            db_sqlite.inicializar_dados_exemplo()
            
            if db_mongo.testar_conexao():
                db_mongo.inicializar_dados_exemplo()
                st.success("Dados de exemplo inicializados com sucesso!")
            else:
                st.warning("MongoDB não disponível. Apenas dados SQLite foram inicializados.")

def main():
    st.title("🗺️ Persistência Poliglota: SQLite + MongoDB + Geoprocessamento")
    st.markdown("---")
    
    db_sqlite.criar_tabelas()
    
    st.sidebar.title("📋 Menu")
    
    mongo_disponivel = db_mongo.testar_conexao()
    if mongo_disponivel:
        st.sidebar.success("✅ MongoDB conectado")
    else:
        st.sidebar.error("❌ MongoDB não disponível")
    
    inicializar_dados()
    
    opcoes_menu = [
        "🏠 Dashboard",
        "🏙️ Gerenciar Cidades (SQLite)",
        "📍 Gerenciar Locais (MongoDB)",
        "🌍 Consultas Geográficas",
        "🗺️ Visualização no Mapa",
        "📊 Estatísticas",
        "🔍 Verificar Dados (Debug)"
    ]
    
    escolha = st.sidebar.selectbox("Selecione uma opção:", opcoes_menu)
    
    if escolha == "🏠 Dashboard":
        mostrar_dashboard()
    elif escolha == "🏙️ Gerenciar Cidades (SQLite)":
        gerenciar_cidades()
    elif escolha == "📍 Gerenciar Locais (MongoDB)":
        gerenciar_locais()
    elif escolha == "🌍 Consultas Geográficas":
        consultas_geograficas()
    elif escolha == "🗺️ Visualização no Mapa":
        visualizacao_mapa()
    elif escolha == "📊 Estatísticas":
        mostrar_estatisticas()
    elif escolha == "🔍 Verificar Dados (Debug)":
        verificar_dados()

def mostrar_dashboard():
    st.header("🏠 Dashboard Principal")
    
    col1, col2, col3 = st.columns(3)
    
    with col1:
        st.subheader("🏙️ Cidades (SQLite)")
        estados = db_sqlite.listar_estados()
        cidades = db_sqlite.listar_cidades()
        
        st.metric("Estados", len(estados))
        st.metric("Cidades", len(cidades))
    
    with col2:
        st.subheader("📍 Locais (MongoDB)")
        if db_mongo.testar_conexao():
            stats = db_mongo.obter_estatisticas()
            st.metric("Total de Locais", stats.get("total_locais", 0))
            
            if stats.get("locais_por_categoria"):
                categorias = len(stats["locais_por_categoria"])
                st.metric("Categorias", categorias)
        else:
            st.error("MongoDB não disponível")
    
    with col3:
        st.subheader("🌍 Geoprocessamento")
        st.info("Funcionalidades disponíveis:")
        st.write("• Cálculo de distâncias")
        st.write("• Busca por proximidade")
        st.write("• Visualização em mapas")
        st.write("• Análise geográfica")

def gerenciar_cidades():
    st.header("🏙️ Gerenciar Cidades (SQLite)")

    if 'cidade_adicionada_sucesso' in st.session_state:
        st.success(f"✅ {st.session_state.cidade_adicionada_sucesso}")
        del st.session_state.cidade_adicionada_sucesso
    
    tab1, tab2 = st.tabs(["📋 Listar Cidades", "➕ Adicionar Cidade"])
    
    with tab1:
        st.subheader("Lista de Cidades")
        
        col1, col2 = st.columns([3, 1])
        with col1:
            estados = db_sqlite.listar_estados()
            opcoes_estado = ["Todos"] + [f"{estado[1]} - {estado[2]}" for estado in estados]
            estado_selecionado = st.selectbox("Filtrar por estado:", opcoes_estado)
        with col2:
            if st.button("🔄 Atualizar Lista", key="refresh_cidades"):
                st.rerun()
        
        if estado_selecionado == "Todos":
            cidades = db_sqlite.listar_cidades()
        else:
            estado_id = next(estado[0] for estado in estados if f"{estado[1]} - {estado[2]}" == estado_selecionado)
            cidades = db_sqlite.listar_cidades(estado_id)
        
        if cidades:
            df_cidades = pd.DataFrame(cidades, columns=["ID", "Cidade", "População", "Estado", "UF"])
            st.dataframe(df_cidades, use_container_width=True)
        else:
            st.info("Nenhuma cidade encontrada.")
    
    with tab2:
        st.subheader("Adicionar Nova Cidade")
        
        with st.form("form_cidade"):
            col1, col2 = st.columns(2)
            
            with col1:
                nome_cidade = st.text_input("Nome da Cidade *")
                
                if estados:
                    opcoes_estados = [f"{estado[1]} - {estado[2]}" for estado in estados]
                    estado_escolhido = st.selectbox("Estado *", opcoes_estados)
                    estado_id = next(estado[0] for estado in estados if f"{estado[1]} - {estado[2]}" == estado_escolhido)
                else:
                    st.error("Nenhum estado cadastrado. Adicione estados primeiro.")
                    return
            
            with col2:
                populacao = st.number_input("População", min_value=0, value=0)
            
            submitted = st.form_submit_button("Adicionar Cidade")
            
            if submitted:
                if nome_cidade and estado_id:
                    try:
                        cidade_id = db_sqlite.inserir_cidade(nome_cidade, estado_id, populacao if populacao > 0 else None)
                        if cidade_id:
                            st.session_state.cidade_adicionada_sucesso = f"Cidade '{nome_cidade}' adicionada com sucesso!"
                            st.rerun()
                        else:
                            st.error("Erro ao adicionar cidade.")
                    except Exception as e:
                        st.error(f"Erro: {e}")
                else:
                    st.error("Por favor, preencha todos os campos obrigatórios.")

def gerenciar_locais():
    st.header("📍 Gerenciar Locais (MongoDB)")
    
    if 'local_adicionado_sucesso' in st.session_state:
        st.success(f"✅ {st.session_state.local_adicionado_sucesso}")
        del st.session_state.local_adicionado_sucesso
    
    if not db_mongo.testar_conexao():
        st.error("❌ MongoDB não disponível. Verifique a conexão.")
        return
    
    tab1, tab2 = st.tabs(["📋 Listar Locais", "➕ Adicionar Local"])
    
    with tab1:
        st.subheader("Lista de Locais")
        
        col1, col2, col3 = st.columns([2, 2, 1])
        with col1:
            filtro_cidade = st.text_input("Filtrar por cidade:")
        with col2:
            stats = db_mongo.obter_estatisticas()
            categorias = [cat["_id"] for cat in stats.get("locais_por_categoria", [])]
            filtro_categoria = st.selectbox("Filtrar por categoria:", ["Todas"] + categorias)
        with col3:
            col3_1, col3_2 = st.columns(2)
            with col3_1:
                if st.button("🔄 Atualizar"):
                    st.rerun()
            with col3_2:
                if st.button("🧹 Limpar Duplicatas"):
                    removidos = db_mongo.limpar_duplicatas()
                    if removidos > 0:
                        st.success(f"Removidos {removidos} locais duplicados!")
                        st.rerun()
                    else:
                        st.info("Nenhuma duplicata encontrada.")
        
        locais = db_mongo.listar_locais(
            cidade=filtro_cidade if filtro_cidade else None,
            categoria=filtro_categoria if filtro_categoria != "Todas" else None
        )
        
        if locais:
            for idx, local in enumerate(locais):
                with st.expander(f"📍 {local['nome_local']} - {local['cidade']}"):
                    col1, col2 = st.columns(2)
                    
                    with col1:
                        st.write(f"**Categoria:** {local.get('categoria', 'N/A')}")
                        st.write(f"**Descrição:** {local.get('descricao', 'N/A')}")
                        st.write(f"**Endereço:** {local.get('endereco', 'N/A')}")
                    
                    with col2:
                        coords = local["coordenadas"]
                        st.write(f"**Latitude:** {coords['latitude']}")
                        st.write(f"**Longitude:** {coords['longitude']}")
                        
                        col2_1, col2_2 = st.columns(2)
                        unique_key = f"{local['_id']}_{idx}"
                        
                        with col2_1:
                            if st.button("🗺️ Ver no mapa", key=f"map_{unique_key}"):
                                st.session_state[f"show_map_{unique_key}"] = True
                        
                        with col2_2:
                            if st.button("🗑️ Remover", key=f"remove_{unique_key}", type="secondary"):
                                if db_mongo.remover_local(local['_id']):
                                    st.success(f"Local '{local['nome_local']}' removido!")
                                    st.rerun()
                                else:
                                    st.error("Erro ao remover local.")
                        
                        if st.session_state.get(f"show_map_{unique_key}", False):
                            m = folium.Map(
                                location=[coords['latitude'], coords['longitude']], 
                                zoom_start=15
                            )
                            folium.Marker(
                                [coords['latitude'], coords['longitude']],
                                popup=local['nome_local'],
                                tooltip=local['nome_local']
                            ).add_to(m)
                            st_folium(m, height=200, width=300, key=f"folium_{unique_key}")
        else:
            st.info("Nenhum local encontrado.")
    
    with tab2:
        st.subheader("Adicionar Novo Local")
        
        with st.form("form_local"):
            col1, col2 = st.columns(2)
            
            with col1:
                nome_local = st.text_input("Nome do Local *")
                cidade_local = st.text_input("Cidade *")
                categoria_local = st.selectbox("Categoria", [
                    "Turístico", "Cultural", "Comercial", "Educacional", 
                    "Saúde", "Transporte", "Lazer", "Religioso", "Geral"
                ])
                endereco_local = st.text_area("Endereço completo")
            
            with col2:
                latitude = st.number_input("Latitude *", format="%.6f", value=-7.115320)
                longitude = st.number_input("Longitude *", format="%.6f", value=-34.861000)
                descricao_local = st.text_area("Descrição")
            
            submitted = st.form_submit_button("Adicionar Local")
            
            if submitted:
                if nome_local and cidade_local and latitude and longitude:
                    if geoprocessamento.validar_coordenadas(latitude, longitude):
                        coordenadas = {"latitude": latitude, "longitude": longitude}
                        
                        try:
                            local_id = db_mongo.inserir_local(
                                nome_local, cidade_local, coordenadas,
                                descricao_local, categoria_local, endereco_local
                            )
                            
                            if local_id == "DUPLICADO":
                                st.warning(f"⚠️ Já existe um local com o nome '{nome_local}' nesta cidade e coordenadas!")
                            elif local_id:
                                # Armazenar mensagem de sucesso no session state
                                st.session_state.local_adicionado_sucesso = f"Local '{nome_local}' adicionado com sucesso!"
                                st.rerun()
                            else:
                                st.error("Erro ao adicionar local.")
                        except Exception as e:
                            st.error(f"Erro: {e}")
                    else:
                        st.error("Coordenadas inválidas. Verifique os valores.")
                else:
                    st.error("Por favor, preencha todos os campos obrigatórios.")

def consultas_geograficas():
    st.header("🌍 Consultas Geográficas")
    
    if not db_mongo.testar_conexao():
        st.error("❌ MongoDB não disponível.")
        return
    
    tab1, tab2, tab3 = st.tabs(["📏 Calcular Distância", "🎯 Locais Próximos", "🔍 Análise Geográfica"])
    
    with tab1:
        st.subheader("Calcular Distância entre Dois Pontos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            st.write("**Ponto 1:**")
            lat1 = st.number_input("Latitude 1", format="%.6f", value=-7.115320, key="lat1")
            lon1 = st.number_input("Longitude 1", format="%.6f", value=-34.861000, key="lon1")
        
        with col2:
            st.write("**Ponto 2:**")
            lat2 = st.number_input("Latitude 2", format="%.6f", value=-7.147500, key="lat2")
            lon2 = st.number_input("Longitude 2", format="%.6f", value=-34.798400, key="lon2")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Calcular Distância"):
                coord1 = {"latitude": lat1, "longitude": lon1}
                coord2 = {"latitude": lat2, "longitude": lon2}
                
                distancia = geoprocessamento.calcular_distancia(coord1, coord2)
                
                if distancia is not None:
                    st.session_state.distancia_resultado = {
                        'distancia': distancia,
                        'lat1': lat1, 'lon1': lon1,
                        'lat2': lat2, 'lon2': lon2
                    }
                else:
                    st.session_state.distancia_resultado = None
                    st.error("Erro ao calcular distância.")
        
        with col_btn2:
            if st.button("Limpar Resultado"):
                if 'distancia_resultado' in st.session_state:
                    del st.session_state.distancia_resultado
        
        if 'distancia_resultado' in st.session_state and st.session_state.distancia_resultado:
            resultado = st.session_state.distancia_resultado
            st.success(f"**Distância:** {resultado['distancia']} km")
            
            m = folium.Map(location=[(resultado['lat1']+resultado['lat2'])/2, (resultado['lon1']+resultado['lon2'])/2], zoom_start=12)
            
            folium.Marker([resultado['lat1'], resultado['lon1']], popup="Ponto 1", icon=folium.Icon(color='red')).add_to(m)
            folium.Marker([resultado['lat2'], resultado['lon2']], popup="Ponto 2", icon=folium.Icon(color='blue')).add_to(m)
            
            folium.PolyLine(
                locations=[[resultado['lat1'], resultado['lon1']], [resultado['lat2'], resultado['lon2']]],
                color='green',
                weight=3,
                opacity=0.7
            ).add_to(m)
            
            st_folium(m, height=400, key="consulta_distancia")
    
    with tab2:
        st.subheader("Encontrar Locais Próximos")
        
        col1, col2 = st.columns(2)
        
        with col1:
            ref_lat = st.number_input("Latitude de referência", format="%.6f", value=-7.115320)
            ref_lon = st.number_input("Longitude de referência", format="%.6f", value=-34.861000)
        
        with col2:
            raio = st.number_input("Raio de busca (km)", min_value=0.1, value=10.0, step=0.1)
            filtro_cidade_busca = st.text_input("Filtrar por cidade (opcional):")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Buscar Locais Próximos"):
                coord_ref = {"latitude": ref_lat, "longitude": ref_lon}
                
                locais_proximos = geoprocessamento.listar_locais_proximos(
                    coord_ref, raio, 
                    cidade=filtro_cidade_busca if filtro_cidade_busca else None
                )
                
                st.session_state.locais_proximos_resultado = {
                    'locais': locais_proximos,
                    'ref_lat': ref_lat,
                    'ref_lon': ref_lon,
                    'raio': raio
                }
        
        with col_btn2:
            if st.button("Limpar Busca"):
                if 'locais_proximos_resultado' in st.session_state:
                    del st.session_state.locais_proximos_resultado
        
        if 'locais_proximos_resultado' in st.session_state and st.session_state.locais_proximos_resultado:
            resultado = st.session_state.locais_proximos_resultado
            locais_proximos = resultado['locais']
            ref_lat = resultado['ref_lat']
            ref_lon = resultado['ref_lon']
            raio = resultado['raio']
            
            if locais_proximos:
                st.success(f"Encontrados {len(locais_proximos)} locais dentro de {raio} km:")
                
                dados_tabela = []
                for local in locais_proximos:
                    dados_tabela.append({
                        "Local": local["nome_local"],
                        "Cidade": local["cidade"],
                        "Categoria": local.get("categoria", "N/A"),
                        "Distância (km)": local["distancia_km"]
                    })
                
                df_proximos = pd.DataFrame(dados_tabela)
                st.dataframe(df_proximos, use_container_width=True)
                
                m = folium.Map(location=[ref_lat, ref_lon], zoom_start=12)
                
                folium.Marker(
                    [ref_lat, ref_lon], 
                    popup="Ponto de Referência",
                    icon=folium.Icon(color='red', icon='star')
                ).add_to(m)
                
                folium.Circle(
                    location=[ref_lat, ref_lon],
                    radius=raio * 1000,
                    color='red',
                    fillColor='red',
                    fillOpacity=0.1
                ).add_to(m)
                
                for local in locais_proximos:
                    coords = local["coordenadas"]
                    folium.Marker(
                        [coords["latitude"], coords["longitude"]],
                        popup=f"{local['nome_local']} ({local['distancia_km']} km)",
                        icon=folium.Icon(color='blue')
                    ).add_to(m)
                
                st_folium(m, height=500, key="consulta_proximos")
            else:
                st.info("Nenhum local encontrado no raio especificado.")

    with tab3:
        st.subheader("Análise Geográfica")
        
        cidade_analise = st.text_input("Analisar cidade (deixe vazio para todos):")
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("Gerar Análise"):
                analise = geoprocessamento.analisar_distribuicao_geografica(
                    cidade=cidade_analise if cidade_analise else None
                )
                
                st.session_state.analise_resultado = analise
        
        with col_btn2:
            if st.button("Limpar Análise"):
                if 'analise_resultado' in st.session_state:
                    del st.session_state.analise_resultado
        
        if 'analise_resultado' in st.session_state and st.session_state.analise_resultado:
            analise = st.session_state.analise_resultado
            
            if "erro" not in analise:
                col1, col2 = st.columns(2)
                
                with col1:
                    st.subheader("📊 Estatísticas")
                    st.metric("Total de Locais", analise["total_locais"])
                    
                    stats_dist = analise["estatisticas_distancia"]
                    st.metric("Distância Média do Centro", f"{stats_dist['media_km']} km")
                    st.metric("Distância Máxima", f"{stats_dist['maxima_km']} km")
                    st.metric("Distância Mínima", f"{stats_dist['minima_km']} km")
                
                with col2:
                    st.subheader("🎯 Centro Geográfico")
                    centro = analise["centro_geografico"]
                    st.write(f"**Latitude:** {centro['latitude']}")
                    st.write(f"**Longitude:** {centro['longitude']}")
                    
                    bbox = analise["bounding_box"]
                    st.write("**Bounding Box:**")
                    st.write(f"Lat: {bbox['min_lat']} a {bbox['max_lat']}")
                    st.write(f"Lon: {bbox['min_lon']} a {bbox['max_lon']}")
            else:
                st.error(f"Erro na análise: {analise['erro']}")

def visualizacao_mapa():
    st.header("🗺️ Visualização no Mapa")
    
    if not db_mongo.testar_conexao():
        st.error("❌ MongoDB não disponível.")
        return
    
    col1, col2 = st.columns(2)
    
    with col1:
        filtro_cidade_mapa = st.text_input("Filtrar por cidade:")
    
    with col2:
        stats = db_mongo.obter_estatisticas()
        categorias = [cat["_id"] for cat in stats.get("locais_por_categoria", [])]
        filtro_categoria_mapa = st.selectbox("Filtrar por categoria:", ["Todas"] + categorias, key="cat_mapa")
    
    locais = db_mongo.listar_locais(
        cidade=filtro_cidade_mapa if filtro_cidade_mapa else None,
        categoria=filtro_categoria_mapa if filtro_categoria_mapa != "Todas" else None
    )
    
    if locais:
        centro = geoprocessamento.obter_centro_geografico(locais)
        
        if centro:
            m = folium.Map(location=[centro["latitude"], centro["longitude"]], zoom_start=10)
            
            cores_categoria = {
                "Turístico": "red",
                "Cultural": "blue",
                "Comercial": "green",
                "Educacional": "purple",
                "Saúde": "orange",
                "Transporte": "gray",
                "Lazer": "pink",
                "Religioso": "darkblue",
                "Geral": "lightblue"
            }
            
            for local in locais:
                coords = local["coordenadas"]
                categoria = local.get("categoria", "Geral")
                cor = cores_categoria.get(categoria, "blue")
                
                popup_text = f"""
                <b>{local['nome_local']}</b><br>
                Cidade: {local['cidade']}<br>
                Categoria: {categoria}<br>
                Descrição: {local.get('descricao', 'N/A')[:100]}...
                """
                
                folium.Marker(
                    [coords["latitude"], coords["longitude"]],
                    popup=folium.Popup(popup_text, max_width=300),
                    tooltip=local["nome_local"],
                    icon=folium.Icon(color=cor, icon='info-sign')
                ).add_to(m)
            
            st_folium(m, height=600, width=None, key="visualizacao_mapa")
            
            st.subheader("🏷️ Legenda de Cores")
            cols = st.columns(3)
            for i, (categoria, cor) in enumerate(cores_categoria.items()):
                with cols[i % 3]:
                    st.write(f"🔴 {categoria}" if cor == "red" else 
                            f"🔵 {categoria}" if cor == "blue" else
                            f"🟢 {categoria}" if cor == "green" else
                            f"🟣 {categoria}" if cor == "purple" else
                            f"🟠 {categoria}" if cor == "orange" else
                            f"⚫ {categoria}" if cor == "gray" else
                            f"🌸 {categoria}" if cor == "pink" else
                            f"🔷 {categoria}" if cor == "darkblue" else
                            f"🔷 {categoria}")
        else:
            st.error("Erro ao calcular centro do mapa.")
    else:
        st.info("Nenhum local encontrado para exibir no mapa.")

def mostrar_estatisticas():
    st.header("📊 Estatísticas Detalhadas")
    
    st.subheader("🏙️ Dados SQLite")
    
    estados = db_sqlite.listar_estados()
    cidades = db_sqlite.listar_cidades()
    
    if estados and cidades:
        dados_estados = {}
        for cidade in cidades:
            estado = cidade[4]
            dados_estados[estado] = dados_estados.get(estado, 0) + 1
        
        fig_estados = px.bar(
            x=list(dados_estados.keys()),
            y=list(dados_estados.values()),
            title="Número de Cidades por Estado",
            labels={"x": "Estado", "y": "Número de Cidades"}
        )
        st.plotly_chart(fig_estados, use_container_width=True)
    
    if db_mongo.testar_conexao():
        st.subheader("📍 Dados MongoDB")
        
        stats = db_mongo.obter_estatisticas()
        
        if stats.get("locais_por_categoria"):
            categorias = [cat["_id"] for cat in stats["locais_por_categoria"]]
            quantidades = [cat["count"] for cat in stats["locais_por_categoria"]]
            
            fig_categorias = px.pie(
                values=quantidades,
                names=categorias,
                title="Distribuição de Locais por Categoria"
            )
            st.plotly_chart(fig_categorias, use_container_width=True)
        
        if stats.get("locais_por_cidade"):
            cidades_mongo = [cidade["_id"] for cidade in stats["locais_por_cidade"][:10]]
            quantidades_cidade = [cidade["count"] for cidade in stats["locais_por_cidade"][:10]]
            
            fig_cidades = px.bar(
                x=cidades_mongo,
                y=quantidades_cidade,
                title="Top 10 Cidades com Mais Locais Cadastrados",
                labels={"x": "Cidade", "y": "Número de Locais"}
            )
            fig_cidades.update_layout(xaxis_tickangle=45)
            st.plotly_chart(fig_cidades, use_container_width=True)
    
    else:
        st.error("MongoDB não disponível para estatísticas.")

def verificar_dados():
    st.header("🔍 Verificação de Dados (Debug)")
    
    col1, col2 = st.columns(2)
    
    with col1:
        st.subheader("🗄️ Status das Conexões")
        
        try:
            estados = db_sqlite.listar_estados()
            cidades = db_sqlite.listar_cidades()
            st.success("✅ SQLite conectado")
            st.write(f"- Estados: {len(estados)}")
            st.write(f"- Cidades: {len(cidades)}")
        except Exception as e:
            st.error(f"❌ SQLite erro: {e}")
        
        if db_mongo.testar_conexao():
            st.success("✅ MongoDB conectado")
            
            estrutura = db_mongo.verificar_estrutura_dados()
            if estrutura:
                st.write(f"- Total documentos: {estrutura['total_documentos']}")
                st.write(f"- Campos encontrados: {', '.join(estrutura['campos_encontrados'])}")
            else:
                st.error("Erro ao verificar estrutura do MongoDB")
        else:
            st.error("❌ MongoDB não conectado")
    
    with col2:
        st.subheader("📊 Dados MongoDB (JSON)")
        
        if db_mongo.testar_conexao():
            if st.button("📥 Exportar Todos os Dados"):
                dados = db_mongo.exportar_dados_json()
                if dados:
                    import json
                    st.json(dados, expanded=False)
                    
                    dados_str = json.dumps(dados, indent=2, ensure_ascii=False)
                    st.download_button(
                        label="💾 Download JSON",
                        data=dados_str,
                        file_name="locais_mongodb.json",
                        mime="application/json"
                    )
                else:
                    st.error("Erro ao exportar dados")
            
            if st.button("🔬 Analisar Estrutura"):
                estrutura = db_mongo.verificar_estrutura_dados()
                if estrutura:
                    st.subheader("Amostra de Dados:")
                    for i, doc in enumerate(estrutura['amostra_dados']):
                        st.write(f"**Documento {i+1}:**")
                        st.json(doc, expanded=True)
                        st.markdown("---")
                else:
                    st.error("Erro ao analisar estrutura")
        else:
            st.error("MongoDB não disponível")
    
    st.subheader("🧪 Teste de Inserção")
    
    with st.expander("Testar cadastro de local"):
        col_test1, col_test2 = st.columns(2)
        
        with col_test1:
            nome_teste = st.text_input("Nome do local (teste)", value="Local de Teste")
            cidade_teste = st.text_input("Cidade (teste)", value="Recife")
        
        with col_test2:
            lat_teste = st.number_input("Latitude (teste)", value=-8.0476, format="%.6f")
            lon_teste = st.number_input("Longitude (teste)", value=-34.8770, format="%.6f")
        
        if st.button("🧪 Inserir Local de Teste"):
            if db_mongo.testar_conexao():
                coordenadas = {"latitude": lat_teste, "longitude": lon_teste}
                resultado = db_mongo.inserir_local(
                    nome_teste, cidade_teste, coordenadas,
                    "Local inserido para teste", "Teste", "Endereço de teste"
                )
                
                if resultado and resultado != "DUPLICADO":
                    st.success(f"✅ Local de teste inserido com ID: {resultado}")
                    
                    st.write("**Verificando o que foi salvo:**")
                    dados_atuais = db_mongo.exportar_dados_json()
                    local_inserido = None
                    
                    for local in dados_atuais:
                        if local["_id"] == resultado:
                            local_inserido = local
                            break
                    
                    if local_inserido:
                        st.json(local_inserido, expanded=True)
                    
                elif resultado == "DUPLICADO":
                    st.warning("⚠️ Local já existe (duplicado)")
                else:
                    st.error("❌ Erro ao inserir local")
            else:
                st.error("MongoDB não conectado")

    st.subheader("🛠️ Comandos de Manutenção")
    
    col3, col4 = st.columns(2)
    
    with col3:
        if st.button("🧹 Limpar Todas as Duplicatas"):
            if db_mongo.testar_conexao():
                removidos = db_mongo.limpar_duplicatas()
                st.success(f"Removidos {removidos} documentos duplicados")
            else:
                st.error("MongoDB não disponível")
    
    with col4:
        if st.button("🔄 Reinicializar Dados"):
            if st.checkbox("Confirmar reinicialização"):
                db_sqlite.inicializar_dados_exemplo()
                if db_mongo.testar_conexao():
                    db_mongo.inicializar_dados_exemplo()
                st.success("Dados reinicializados!")
    
    st.subheader("💻 Verificação Direta MongoDB")
    
    if st.button("🔍 Executar Verificação MongoDB via Terminal"):
        st.info("Para verificar o MongoDB diretamente, execute no terminal:")
        
        commands = [
            "docker ps  # Verificar se o container MongoDB está rodando",
            "docker logs projeto_persistencia_poliglota-mongodb-1  # Ver logs do MongoDB",
            "docker exec -it projeto_persistencia_poliglota-mongodb-1 mongosh  # Conectar ao MongoDB",
        ]
        
        for cmd in commands:
            st.code(cmd, language="bash")
        
        st.write("**Comandos MongoDB dentro do container:**")
        mongo_commands = [
            "use poliglota  # Selecionar database",
            "db.locais.find().pretty()  # Ver todos os locais",
            "db.locais.countDocuments({})  # Contar documentos",
            "db.locais.findOne()  # Ver um documento de exemplo"
        ]
        
        for cmd in mongo_commands:
            st.code(cmd, language="javascript")

if __name__ == "__main__":
    main()
