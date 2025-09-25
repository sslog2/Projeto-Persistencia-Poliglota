# Projeto Persistência Poliglota

Uma aplicação web desenvolvida com **Streamlit** que demonstra o conceito de **Persistência Poliglota** usando **SQLite** e **MongoDB** para diferentes tipos de dados, integrada com funcionalidades de **geoprocessamento**.

## Sobre o Projeto

Este projeto implementa uma solução de persistência poliglota onde:
- **SQLite**: Armazena dados estruturados relacionais
- **MongoDB**: Armazena dados de localização geográfica em formato NoSQL
- **Geoprocessamento**: Realiza cálculos de distância e análises espaciais

A aplicação permite gerenciar locais geográficos, calcular distâncias entre pontos e visualizar dados em mapas interativos.

## Tecnologias Utilizadas

- **Python 3.11**
- **Streamlit** - Interface web
- **SQLite** - Banco de dados relacional
- **MongoDB** - Banco de dados NoSQL
- **Folium** - Mapas interativos
- **Plotly** - Gráficos e visualizações
- **GeoPy** - Cálculos geográficos
- **Docker & Docker Compose** - Containerização

## Arquitetura

```
┌─────────────────┐    ┌─────────────────┐    ┌─────────────────┐
│   Streamlit     │    │     SQLite      │    │    MongoDB      │
│   (Frontend)    │◄──►│  (Dados Rel.)   │    │ (Dados Geo.)    │
└─────────────────┘    └─────────────────┘    └─────────────────┘
         │                                              │
         └──────────────────────┬───────────────────────┘
                                │
                   ┌─────────────────┐
                   │ Geoprocessamento│
                   │   (GeoPy)       │
                   └─────────────────┘
```

## Componentes do Sistema

### Serviços Docker

1. **MongoDB** (porta 27017)
   - Banco de dados NoSQL para dados geográficos
   - Autenticação configurada (admin/admin123)

2. **Mongo Express** (porta 8081)
   - Interface web para administração do MongoDB
   - Acesso: http://localhost:8081 (admin/admin123)

3. **Aplicação Streamlit** (porta 8501)
   - Interface principal da aplicação
   - Acesso: http://localhost:8501

### Estrutura de Arquivos

```
projeto_persistencia_poliglota/
├── app.py                 # Aplicação principal Streamlit
├── db_sqlite.py          # Módulo SQLite
├── db_mongo.py           # Módulo MongoDB
├── geoprocessamento.py   # Módulo de cálculos geográficos
├── docker-compose.yml    # Configuração dos serviços
├── Dockerfile           # Imagem da aplicação
├── requirements.txt     # Dependências Python
├── init-mongo.js        # Script de inicialização MongoDB
├── .env                 # Variáveis de ambiente (criar a partir do .env.example)
├── .env.example         # Template das variáveis de ambiente
└── README.md           # Este arquivo
```

## Como Executar

### Pré-requisitos

- Docker
- Docker Compose

### 1. Clone o repositório

```bash
git clone <url-do-repositorio>
cd projeto_persistencia_poliglota
```

### 2. Configure as variáveis de ambiente

```bash
# Copie o arquivo de exemplo
cp .env.example .env

# Edite o arquivo .env conforme necessário
```

### 3. Execute com Docker Compose

```bash
docker-compose up -d
```

### 4. Acesse as aplicações

- **Aplicação Principal**: http://localhost:8501
- **Mongo Express**: http://localhost:8081
  - Usuário: `admin`
  - Senha: `admin123`

### 5. Para parar os serviços

```bash
docker-compose down
```

## Estrutura dos Dados

### SQLite (Dados Relacionais)

Tabela principal para armazenar informações estruturadas dos locais.

### MongoDB (Dados Geográficos)

```json
{
  "_id": "ObjectId",
  "nome_local": "string",
  "cidade": "string",
  "coordenadas": {
    "latitude": "number",
    "longitude": "number"
  },
  "descricao": "string",
  "categoria": "string",
  "endereco": "string",
  "data_criacao": "ISODate"
}
```

## Funcionalidades

### Gerenciamento de Locais

- ✅ Cadastro de novos locais
- ✅ Visualização em mapas interativos
- ✅ Edição e exclusão de locais
- ✅ Categorização de locais

### Análises e Relatórios

- ✅ Cálculo de distâncias entre pontos
- ✅ Relatórios por categoria
- ✅ Visualizações gráficas
- ✅ Exportação de dados

### Geoprocessamento

- ✅ Cálculo de distância geodésica
- ✅ Algoritmo de Haversine
- ✅ Localização de pontos próximos
- ✅ Análise espacial básica

## Configuração de Desenvolvimento

### Executar Localmente (sem Docker)

1. **Instale as dependências**:
```bash
pip install -r requirements.txt
```

2. **Configure o MongoDB** (se executando localmente):
```bash
# Ajuste a variável MONGO_URI em db_mongo.py
MONGO_URI = "mongodb://localhost:27017/"
```

3. **Execute a aplicação**:
```bash
streamlit run app.py
```
