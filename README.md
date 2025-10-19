# BlindStyle Backend

Backend da aplicação BlindStyle desenvolvido com FastAPI.

## Estrutura do Projeto

```
BlindStyle_Back/
├── src/
│   ├── controllers/      # Endpoints e rotas da API
│   ├── app_services/     # Lógica de aplicação
│   ├── services/         # Regras de negócio
│   ├── repositories/     # Camada de acesso a dados
│   ├── utils/            # Funções utilitárias
│   ├── configs/          # Configurações do projeto
    ├── core/             # Injeção de dependência, banco e segurança
    ├── models/           # Modelos do Banco
    ├── schemas/          # Estrtura de Dados

```

## Requisitos

- Python 3.8+
- FastAPI
- Outros requisitos listados em `requirements.txt`

## Instalação

1. Clone o repositório
2. Crie um ambiente virtual:
   ```bash
   python -m venv venv
   ```
3. Ative o ambiente virtual:
   ```bash
   # Windows
   .\venv\Scripts\activate
   ```
4. Instale as dependências:
   ```bash
   pip install -r requirements.txt
   ```

## Executando o projeto

```bash
uvicorn src.main:app --reload
```

A API estará disponível em `http://localhost:8000`
Documentação Swagger UI: `http://localhost:8000/docs`