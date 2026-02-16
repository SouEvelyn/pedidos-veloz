from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import httpx
import uvicorn

app = FastAPI(title="API Gateway - Pedidos Veloz")

# URLs dos serviços internos (injetadas via env no docker-compose)
PEDIDOS_URL = "http://pedidos-service:8001"
PAGAMENTOS_URL = "http://pagamentos-service:8002"
ESTOQUE_URL = "http://estoque-service:8003"

class PedidoRequest(BaseModel):
    cliente: str
    itens: List[dict]

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "api-gateway"}

@app.post("/pedidos")
async def criar_pedido(pedido: PedidoRequest):
    """Fluxo completo: Pedido → Pagamento → Estoque"""
    try:
        async with httpx.AsyncClient(timeout=10.0) as client:
            # 1. Cria pedido
            resp_pedidos = await client.post(f"{PEDIDOS_URL}/pedidos", json=pedido.dict())
            if resp_pedidos.status_code != 201:
                raise HTTPException(status_code=400, detail="Erro ao criar pedido")
            
            pedido_data = resp_pedidos.json()
            
            # 2. Processa pagamento
            resp_pagamento = await client.post(
                f"{PAGAMENTOS_URL}/pagamentos", 
                json={"pedido_id": pedido_data["id"], "valor": 100.00}
            )
            if resp_pagamento.status_code != 200:
                raise HTTPException(status_code=400, detail="Pagamento recusado")
            
            return {
                "pedido_id": pedido_data["id"],
                "status": "aprovado",
                "cliente": pedido.cliente,
                "pagamento": resp_pagamento.json()
            }
    except httpx.ConnectTimeout:
        raise HTTPException(status_code=503, detail="Serviços internos indisponíveis")

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8080)
