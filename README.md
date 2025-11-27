# GreenEats - Módulo de Produtos

Projeto demonstrativo com backend em FastAPI integrado ao Airtable e frontend simples em HTML/CSS/JS.

## Estrutura

```
backend/
  app.py
  airtable_client.py
  requirements.txt
  .env.example
frontend/
  index.html
  styles.css
  app.js
``` 

## Configuração Backend

1. Acesse [Airtable](https://airtable.com/), crie uma base e uma tabela chamada `Produtos` com os campos:
   - `titulo` (Single line)
   - `descricao` (Long text)
   - `categoria` (Single select: Fruta, Legume, Verdura)
   - `preco` (Number)
   - `unidade_medida` (Single line)
   - `estoque` (Number)
   - `produtor` (Single line)
2. Copie `.env.example` para `.env` dentro de `backend/` e preencha `AIRTABLE_API_KEY`, `AIRTABLE_BASE_ID`, `AIRTABLE_TABLE_NAME`.
3. Crie e ative um ambiente virtual Python 3.11+. Em seguida:

```bash
cd backend
pip install -r requirements.txt
uvicorn app:app --reload --host 0.0.0.0 --port 8000
```

4. Teste a API: `curl http://localhost:8000/health` deve retornar `{"status":"ok"}`.

## Frontend

O cockpit web agora mostra métricas, log de eventos, detalhes do produto selecionado e permite cadastrar novos itens diretamente contra a API.

1. Em outro terminal execute:

```bash
cd frontend
python -m http.server 5173
```

2. Abra `http://localhost:5173` (ou abra `index.html` diretamente) enquanto o backend estiver rodando em `http://localhost:8000`.
3. Ajuste o `API_BASE` em `frontend/app.js` se publicar o backend em outro host/porta.

## Recording / Demo

- Use o Kanban criado para mostrar o fluxo.
- Grave um vídeo curto mostrando: criação de produto via Postman/HTTPie -> listagem aparecendo na página -> atualização/deleção.

## Scripts úteis

- `POST /validar-produto` — usa apenas validações de negócio antes de enviar ao Airtable.
- `POST /produtos` — cria no Airtable e devolve o registro normalizado.
- `GET /produtos` etc — CRUD completo integrado.
