# Finance AI
Gestão financeira pessoal com assistente de IA. Em desenvolvimento (etapa 2: ambiente).

## Executar
    cp .env.example .env      # preencha POSTGRES_PASSWORD
    docker compose up --build

- Interface: http://localhost:5173
- API (documentação): http://localhost:8000/docs

## Testes
    docker compose run --rm --no-deps backend pytest -p no:cacheprovider
    docker compose exec frontend npm run build
