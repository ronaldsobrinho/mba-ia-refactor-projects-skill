# ecommerce-api-legacy

LMS API (com fluxo de checkout) em Node.js/Express usada como entrada do desafio `refactor-arch`.

## Como rodar

```bash
npm install
npm start
```

A aplicação sobe em `http://localhost:3000`. O banco SQLite é em memória e já carrega seeds automaticamente no boot.

Exemplos de requisições estão em `api.http`.

## Configuração

As configurações (porta e credenciais externas) são lidas de variáveis de ambiente — veja `.env.example`. Sem nenhuma variável definida, a aplicação sobe com os mesmos valores padrão de antes (porta `3000`).
