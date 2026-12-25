# Guidelines de Arquitetura — MVC alvo (Fase 3)

Padrão alvo para APIs backend, independente da linguagem. Em uma API REST a "View" é a representação devolvida ao cliente (JSON) e a camada que expõe as rotas: por isso a camada de visualização é `views/` com as **rotas** e, quando necessário, os **serializers**.

## 1. Camadas e responsabilidades

| Camada | Pasta | Responsabilidade | Proibido |
|---|---|---|---|
| **Config** | `config/` | Ler configuração do ambiente (variáveis de ambiente, `.env` se o projeto já usa `python-dotenv`/`dotenv`), com defaults seguros para desenvolvimento. Único lugar com porta, caminho do banco, flags e segredos. | Segredo literal no código. `DEBUG` ligado por padrão. |
| **Models** | `models/` | Acesso a dados (queries parametrizadas ou ORM), definição das entidades/tabelas, regras intrínsecas ao dado (ex.: `is_overdue`, cálculo de total do pedido), agregações e contagens sobre os dados, serialização sem campos sensíveis (`to_dict` sem senha). | Ler `request`/`req`, montar resposta HTTP, imprimir, decidir status code. |
| **Views / Routes** | `views/` (ou `routes/` se o projeto já usa esse nome) | Ligar método + caminho a uma função de controller. Agrupar por recurso (Blueprint / `express.Router`). | Regra de negócio, SQL, validação, `try/except` por rota. |
| **Controllers** | `controllers/` | Concentrar o fluxo de cada caso de uso: ler e validar a entrada, chamar models/services, escolher o status code e montar a resposta no formato original. | SQL, ORM (`Model.query`, `select`), sessão (`db.session`) ou conexão; cálculos, estatísticas e agregações; segredos; `print`. |
| **Services** *(quando necessário)* | `services/` | Integrações externas (e-mail, pagamento, notificação) e casos de uso que envolvem vários models (checkout, relatórios e estatísticas agregadas, escritas em várias etapas). Recebem dependências por parâmetro/construtor. | Ler `request`/`req`. |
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
    ├── database/               # três módulos distintos, nunca juntos
    │   ├── __init__.py
    │   ├── connection.py       # conexão por requisição / instância do ORM (sem estado global mutável)
    │   ├── schema.py           # criação de tabelas (com ORM, o schema são os models)
    │   └── seed.py             # dados iniciais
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
    ├── database/               # três módulos distintos, nunca juntos
    │   ├── connection.js       # conexão, helpers com Promise e transaction() (PB-10)
    │   ├── schema.js           # criação de tabelas
    │   └── seed.js             # dados iniciais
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

Conexão, schema e seed são **três módulos distintos**. O código do seed também não fica no entry point: o composition root, no máximo, chama a função de seed. Em projeto que já tem o módulo do ORM e um script de seed separados, mantenha-os onde estão desde que cada responsabilidade tenha o seu módulo.

Outras stacks seguem o mesmo desenho com a convenção de nomes da linguagem (ex.: `Controllers/`, `Models/`, `Program.cs` como composition root em .NET).

## 3. Adaptação ao nível de organização do projeto

- **Monolito (poucos arquivos com tudo misturado):** criar a estrutura completa acima e mover cada responsabilidade para a sua camada; o arquivo antigo some ou vira o entry point fino.
- **God Class:** quebrar por responsabilidade — conexão, schema e seed → um módulo para cada, em `database/`; cada grupo de rotas → `views/` + `controllers/`; regras de pagamento/checkout → `services/`; queries → `models/`.
- **Camadas parciais (já tem `models/`, `routes/`, `services/`, `utils/`):** manter o que já está no lugar certo (ex.: models ORM), mover o que está no lugar errado (regra da rota → controller/service, validações duplicadas → um módulo único), passar a **usar** o que existe e estava morto (serviço, helper, método de model) e remover o que sobrar duplicado. Renomear `routes/` para `views/` é opcional; o importante é a rota ficar fina. Recursos misturados em um mesmo arquivo de rotas (ex.: categorias dentro de relatórios) vão para o seu próprio módulo.

- **Já refatorado (MVC / em camadas):** não há reestruturação. Cada finding é corrigido no arquivo onde está; módulos novos só quando a correção pede (ex.: separar conexão, schema e seed; mover um cálculo do controller para um service).

## 4. Contrato: o que se preserva e o que a correção muda

A refatoração muda a estrutura e **corrige as falhas**. O contrato original é preservado em tudo o que não for, ele mesmo, a falha. Segurança vence preservação: um finding CRITICAL ou HIGH nunca é mantido para não mudar o comportamento.

Preserve:

1. **Métodos e caminhos** de todas as rotas mapeadas na Fase 1, exceto as que existem só para executar código ou SQL do cliente.
2. **Formato de resposta:** nomes de campos, envelope (ex.: `{"dados": ..., "sucesso": true}`), tipos e status codes dos casos de sucesso e de erro de validação.
3. **Mesmo comando de start e mesma porta padrão.** Mude só o que o comando chama.
4. **Mesmos dados iniciais (seed)** e o mesmo arquivo/tipo de banco, acrescidos apenas do que a autenticação exige (coluna de papel, hash de senha, usuário admin de teste).

Mudanças de contrato **obrigatórias** quando o finding existe, todas listadas na saída da Fase 3 e no README do projeto:

| Finding | Mudança |
|---|---|
| Rota que executa SQL, comando ou código recebido do cliente | A rota é **removida** (passa a responder 404). Não se cria substituta genérica nem lista de comandos permitidos. |
| Rota destrutiva, administrativa, de relatório financeiro ou de exclusão de usuário sem controle de acesso | Exige autenticação **com papel de admin**: sem credencial ou credencial inválida → 401; autenticado sem papel de admin → 403. |
| Rota que altera dados de conta (senha, e-mail, papel, ativo) sem controle de acesso | Exige autenticação do **próprio usuário ou de um admin**: anônimo → 401; outro usuário → 403. Sem isso, a proteção de admin é contornável trocando a senha do admin. |
| Qualquer rota `DELETE` | É destrutiva: exige admin, **todas elas**, citadas ou não no finding. Conferir uma a uma no mapa de endpoints. |
| Token falso ou previsível | O login passa a emitir token assinado com expiração, no mesmo campo de resposta. O token antigo responde 401. |
| Projeto com rota de admin e sem login | Cria-se o login mínimo (ex.: `POST /api/login`) e o papel do usuário. |
| Papel (`role`, `tipo`, `is_admin`) aceito do corpo | Só um admin autenticado atribui papel; dos demais, o campo é ignorado: na criação vale o papel comum, na alteração o papel atual **não muda**. |
| Senha padrão (na requisição, na config ou no seed) | A requisição sem senha responde 400 e nenhuma senha fica escrita no código, nem como valor padrão de variável. |
| Campo sensível na resposta (senha, hash, segredo, caminho do banco) | O campo é removido. |
| Entrada inválida que hoje dá 500 | 400. |

### Nível de acesso de cada rota

Toda rota do mapa de endpoints recebe um nível declarado. **Na dúvida, exige login**; só é pública a rota listada como pública.

| Nível | Rotas |
|---|---|
| Público | home, health, login, cadastro, checkout e leitura de catálogo (produtos, cursos, categorias) |
| Próprio usuário ou admin | perfil e recursos que pertencem a alguém (pedidos, tasks): ver, criar e editar. Listagens devolvem só o que é de quem chama; admin vê tudo |
| Admin | criar e editar catálogo, mudar status de pedido, listar todos os usuários ou pedidos, relatórios e todo `DELETE` |

Rota sem nível definido é finding aberto. A tabela vai na saída da Fase 3 e no README do projeto.

### Credenciais de teste

A validação precisa ser reproduzível a partir de um clone limpo, sem configuração obrigatória:

- O seed cria (ou mantém) um usuário **admin** e um usuário comum de teste, com a senha gravada como hash.
- A senha vem **só** de variável de ambiente (`ADMIN_SEED_PASSWORD`, `USER_SEED_PASSWORD`), sem valor padrão no código. Sem a variável, a conta recebe uma senha aleatória que ninguém conhece e a aplicação sobe normalmente.
- Os valores de teste ficam no `.env.example` (regra na seção 5) e no README.
- O `README.md` do projeto documenta e-mail e senha de teste, marcados como **só para desenvolvimento**, e mostra como obter o token e chamar uma rota protegida.
- O valor de teste existe só na documentação (README e `.env.example`): nenhum arquivo de código o contém.

## 5. Configuração

- Segredos vêm de variáveis de ambiente. Se o segredo não estiver definido: gerar um valor aleatório na inicialização (chave de sessão) ou usar valor vazio (credencial de serviço externo) — nunca um literal. A ausência da variável não pode impedir a aplicação de subir nem um endpoint de responder.
- Valores não secretos (porta, caminho do banco, nível de log) têm default igual ao comportamento original, para o projeto subir sem nenhuma configuração extra.
- `DEBUG` desligado por padrão; liga só por variável de ambiente.
- **Regra única do `.env.example`** (quando o projeto ganhar variáveis novas): segredos (chave de sessão, chaves de API, senhas de banco e de serviços) ficam **vazios**; os únicos valores sensíveis preenchidos são as senhas de teste do seed (`ADMIN_SEED_PASSWORD`, `USER_SEED_PASSWORD`), com o comentário de que são **só para desenvolvimento**; variáveis não secretas podem trazer o valor padrão.
- CORS: o padrão é uma lista de origens **locais de desenvolvimento** (`localhost`/`127.0.0.1`), substituível por variável de ambiente. Nunca `*` como padrão. Projeto que não tinha CORS não precisa ganhar.

## 6. Tratamento de erro

- Um único ponto: `@app.errorhandler(Exception)` + handlers específicos (Flask) ou middleware `(err, req, res, next)` registrado por último (Express).
- Erros de validação viram 400 com a mensagem no formato original do projeto; recurso inexistente, 404; erro inesperado, 500 com mensagem genérica — o detalhe vai para o log, não para o cliente.
- Erros HTTP do próprio framework (rota inexistente 404, método não permitido 405) continuam com o status original: o handler genérico não pode transformá-los em 500.
- Controllers não têm `try/except` genérico por rota; lançam exceções de domínio (ex.: `ValidationError`, `NotFoundError`) que o handler central traduz.

## 7. Checklist de conformidade (usado na validação da Fase 3)

- [ ] Estrutura de diretórios segue o padrão MVC (config, models, views/routes, controllers, middlewares).
- [ ] Configuração extraída para módulo de config (sem segredo hardcoded, sem `DEBUG` fixo).
- [ ] Models abstraem o acesso a dados (nenhum SQL fora de `models/` ou `database/`).
- [ ] Conexão, schema e seed em módulos distintos; nenhum seed no entry point.
- [ ] Controllers sem acesso a ORM, sessão ou conexão e sem cálculos ou agregações.
- [ ] Tipos errados e JSON inválido respondem 400 em criar, atualizar, login e checkout.
- [ ] 10 requisições simultâneas em cada fluxo com transação, sem nenhum 500.
- [ ] Token de conta desativada responde 401 (quando existe campo de ativo).
- [ ] CORS sem `*` por padrão.
- [ ] Sem funções ou constantes sem uso e sem `print`/`console.log` como log.
- [ ] Views/Routes só fazem roteamento.
- [ ] Controllers concentram o fluxo da aplicação.
- [ ] Error handling centralizado.
- [ ] Entry point claro (composition root).
- [ ] Aplicação inicia sem erros.
- [ ] Endpoints preservados respondem como antes (os protegidos, com o token de admin).
- [ ] Nenhuma rota executa SQL, comando ou código vindo do cliente.
- [ ] Rotas de admin respondem 401 sem token e 403 com usuário comum.
- [ ] Nenhuma senha escrita no código, nem no seed, nem como valor padrão.
- [ ] Toda rota tem nível de acesso declarado, e só as listadas como públicas respondem sem token.
- [ ] Toda recomendação de CRITICAL e HIGH aplicada por inteiro.
- [ ] Credenciais de teste documentadas no README.
