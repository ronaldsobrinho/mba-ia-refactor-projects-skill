# Guidelines de Arquitetura — MVC alvo (Fase 3)

Padrão alvo para APIs backend, independente da linguagem. Em uma API REST a "View" é a representação devolvida ao cliente (JSON) e a camada que expõe as rotas: por isso a camada de visualização é `views/` com as **rotas** e, quando necessário, os **serializers**.

## 1. Camadas e responsabilidades

| Camada | Pasta | Responsabilidade | Proibido |
|---|---|---|---|
| **Config** | `config/` | Ler configuração do ambiente (variáveis de ambiente, `.env` se o projeto já usa `python-dotenv`/`dotenv`), com defaults seguros para desenvolvimento. Único lugar com porta, caminho do banco, flags e segredos. | Segredo literal no código. `DEBUG` ligado por padrão. |
| **Models** | `models/` | Acesso a dados (queries parametrizadas ou ORM), definição das entidades/tabelas, regras intrínsecas ao dado (ex.: `is_overdue`, cálculo de total do pedido), serialização sem campos sensíveis (`to_dict` sem senha). | Ler `request`/`req`, montar resposta HTTP, imprimir, decidir status code. |
| **Views / Routes** | `views/` (ou `routes/` se o projeto já usa esse nome) | Ligar método + caminho a uma função de controller. Agrupar por recurso (Blueprint / `express.Router`). | Regra de negócio, SQL, validação, `try/except` por rota. |
| **Controllers** | `controllers/` | Concentrar o fluxo de cada caso de uso: ler e validar a entrada, chamar models/services, escolher o status code e montar a resposta no formato original. | SQL, acesso direto à conexão, segredos, `print`. |
| **Services** *(quando necessário)* | `services/` | Integrações externas (e-mail, pagamento, notificação) e casos de uso que envolvem vários models (checkout, relatórios agregados). Recebem dependências por parâmetro/construtor. | Ler `request`/`req`. |
| **Middlewares** | `middlewares/` | Tratamento de erro centralizado e CORS configurado. | Regra de negócio. |
| **Entry point / composition root** | `app.py` / `src/app.js` (ou `server.js`) | Criar a aplicação, carregar config, inicializar o banco, registrar middlewares, rotas e error handlers, e subir o servidor. É o único lugar que "monta" as dependências. | Rotas definidas inline, regra de negócio. |

Regra de dependência: `views → controllers → services → models → banco`. Nenhuma camada importa uma camada acima dela. `config` pode ser importado por todas.

## 2. Estrutura alvo

### Python / Flask

```
<projeto>/
├── app.py                      # entry point fino: from src.app import create_app; app = create_app(); app.run(...)
├── requirements.txt
└── src/
    ├── __init__.py
    ├── app.py                  # composition root: create_app()
    ├── config/
    │   ├── __init__.py
    │   └── settings.py
    ├── database.py             # conexão por requisição / instância do ORM (sem estado global mutável)
    ├── models/
    │   ├── __init__.py
    │   └── <recurso>_model.py
    ├── controllers/
    │   ├── __init__.py
    │   └── <recurso>_controller.py
    ├── services/               # só se houver integração ou caso de uso multi-model
    ├── views/
    │   ├── __init__.py
    │   └── <recurso>_routes.py # Blueprint por recurso
    └── middlewares/
        ├── __init__.py
        └── error_handler.py
```

### Node.js / Express

```
<projeto>/
├── package.json                # "start" aponta para o novo entry point
└── src/
    ├── app.js                  # composition root: cria o express, registra middlewares, rotas e error handler
    ├── server.js               # sobe o servidor na porta da config (ou app.js faz os dois, se o projeto já era assim)
    ├── config/
    │   └── settings.js
    ├── database.js             # conexão + schema + seed; expõe helpers que retornam Promise
    ├── models/
    │   └── <recurso>Model.js
    ├── controllers/
    │   └── <recurso>Controller.js
    ├── services/
    ├── views/
    │   └── <recurso>Routes.js  # express.Router por recurso
    └── middlewares/
        └── errorHandler.js
```

Outras stacks seguem o mesmo desenho com a convenção de nomes da linguagem (ex.: `Controllers/`, `Models/`, `Program.cs` como composition root em .NET).

## 3. Adaptação ao nível de organização do projeto

- **Monolito (poucos arquivos com tudo misturado):** criar a estrutura completa acima e mover cada responsabilidade para a sua camada; o arquivo antigo some ou vira o entry point fino.
- **God Class:** quebrar por responsabilidade — schema/seed → `database`; cada grupo de rotas → `views/` + `controllers/`; regras de pagamento/checkout → `services/`; queries → `models/`.
- **Camadas parciais (já tem `models/`, `routes/`, `services/`, `utils/`):** manter o que já está no lugar certo (ex.: models ORM), mover o que está no lugar errado (regra da rota → controller/service, validações duplicadas → um módulo único), passar a **usar** o que existe e estava morto (serviço, helper, método de model) e remover o que sobrar duplicado. Renomear `routes/` para `views/` é opcional; o importante é a rota ficar fina. Recursos misturados em um mesmo arquivo de rotas (ex.: categorias dentro de relatórios) vão para o seu próprio módulo.

## 4. Contrato que não pode mudar

A refatoração muda a estrutura, não a API. Preserve:

1. **Mesmos endpoints:** método e caminho de todas as rotas mapeadas na Fase 1.
2. **Mesmo formato de resposta:** nomes de campos, envelope (ex.: `{"dados": ..., "sucesso": true}`), tipos e status codes dos casos de sucesso e de erro de validação.
3. **Mesmo comando de start e mesma porta padrão** (ex.: `python app.py` na 5000, `npm start` na 3000). Mude só o que o comando chama.
4. **Mesmos dados iniciais (seed)** e o mesmo arquivo/tipo de banco.

Mudanças de contrato **permitidas**, porque são a correção de um finding — e que devem ser listadas na saída da Fase 3:

- Remover campos sensíveis das respostas (senha, hash, segredo, caminho do banco).
- Trocar 500 por 400 quando a entrada é inválida.

**Não introduzir** nada que exija configuração ou credencial nova para um endpoint responder — autenticação, token, chave de API, papel de usuário. Isso muda o contrato e impede reproduzir a validação a partir de um clone limpo. Endpoint perigoso sem autenticação (AP-06) é reportado na Fase 2 com a recomendação; na Fase 3 ele só é movido para a sua camada (controller/model próprios, SQL parametrizado onde houver dado do cliente, transação nas escritas) mantendo o comportamento, e aparece na saída como finding remanescente com o motivo.

## 5. Configuração

- Segredos vêm de variáveis de ambiente. Se o segredo não estiver definido: gerar um valor aleatório na inicialização (chave de sessão) ou usar valor vazio (credencial de serviço externo) — nunca um literal. A ausência da variável não pode impedir a aplicação de subir nem um endpoint de responder.
- Valores não secretos (porta, caminho do banco, nível de log) têm default igual ao comportamento original, para o projeto subir sem nenhuma configuração extra.
- `DEBUG` desligado por padrão; liga só por variável de ambiente.
- Se o projeto ganhar variáveis novas, criar/atualizar `.env.example` só com os nomes e valores de exemplo não secretos.

## 6. Tratamento de erro

- Um único ponto: `@app.errorhandler(Exception)` + handlers específicos (Flask) ou middleware `(err, req, res, next)` registrado por último (Express).
- Erros de validação viram 400 com a mensagem no formato original do projeto; recurso inexistente, 404; erro inesperado, 500 com mensagem genérica — o detalhe vai para o log, não para o cliente.
- Erros HTTP do próprio framework (rota inexistente 404, método não permitido 405) continuam com o status original: o handler genérico não pode transformá-los em 500.
- Controllers não têm `try/except` genérico por rota; lançam exceções de domínio (ex.: `ValidationError`, `NotFoundError`) que o handler central traduz.

## 7. Checklist de conformidade (usado na validação da Fase 3)

- [ ] Estrutura de diretórios segue o padrão MVC (config, models, views/routes, controllers, middlewares).
- [ ] Configuração extraída para módulo de config (sem segredo hardcoded, sem `DEBUG` fixo).
- [ ] Models abstraem o acesso a dados (nenhum SQL fora de `models/` ou `database`).
- [ ] Views/Routes só fazem roteamento.
- [ ] Controllers concentram o fluxo da aplicação.
- [ ] Error handling centralizado.
- [ ] Entry point claro (composition root).
- [ ] Aplicação inicia sem erros.
- [ ] Endpoints originais respondem corretamente.
