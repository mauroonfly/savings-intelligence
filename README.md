# Hackathon Savings API

## Setup

### 1. Autenticar no GCP
```bash
gcloud auth application-default login
```

### 2. Instalar dependências
```bash
pip install -r requirements.txt
```

### 3. Rodar a API
```bash
uvicorn main:app --reload --port 8000
```

### 4. Testar localmente
```bash
curl http://localhost:8000/saving-total
```

### 5. Expor via ngrok
```bash
ngrok http 8000
```

### 6. Copiar a URL do ngrok
Exemplo: `https://abc123.ngrok-free.app`  
Usar essa URL no Lovable como `BASE_URL`.

## Endpoints

| Método | Rota | Descrição |
|--------|------|-----------|
| GET | `/saving-total` | Saving total de voos + hotéis |
| GET | `/empresas` | Top 30 empresas por saving |
| GET | `/empresa/{id}/trechos` | Top 5 rotas da empresa |
| GET | `/empresa/{id}/centros-de-custo` | Top 5 centros de custo |
| GET | `/dias-semana` | Dados por dia da semana (estático) |

## Observações

- Manter o terminal com `uvicorn` e o terminal com `ngrok` abertos durante a apresentação
- Adicionar o header `ngrok-skip-browser-warning: true` nas chamadas do Lovable
- Cache de 10 minutos nos endpoints `/saving-total` e `/empresas` para evitar re-execução de queries pesadas
- Autenticação via Application Default Credentials (ADC) — não requer chave JSON
# savings-intelligence
