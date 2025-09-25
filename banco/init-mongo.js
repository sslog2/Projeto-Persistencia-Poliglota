// Inicialização do MongoDB para o projeto Persistência Poliglota
db = db.getSiblingDB('poliglota');

// Criar usuário para a aplicação
db.createUser({
  user: 'app_user',
  pwd: 'app_password',
  roles: [
    {
      role: 'readWrite',
      db: 'poliglota'
    }
  ]
});

// Criar collection de locais
db.createCollection('locais');

// Criar índices para otimizar consultas
db.locais.createIndex({ "cidade": 1 });
db.locais.createIndex({ "categoria": 1 });
db.locais.createIndex({ "coordenadas.latitude": 1, "coordenadas.longitude": 1 });
db.locais.createIndex({ "nome_local": "text", "descricao": "text" });

print('MongoDB inicializado com sucesso para o projeto Persistência Poliglota!');