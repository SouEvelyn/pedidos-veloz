from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import List
import httpx
import uvicorn

app = FastAPI(title="Pedidos Service")

class PedidoRequest(BaseModel):
    cliente: str
    itens: List[dict]

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "pedidos-service"}

@app.post("/pedidos")
async def criar_pedido(pedido: PedidoRequest):
    pedido_id = f"ped-{len(pedido.itens)}-{pedido.cliente[:3]}"
    
    # Valida cada item no estoque
    async with httpx.AsyncClient(timeout=5.0) as client:
        for item in pedido.itens:
            resp = await client.post("http://estoque-service:8003/reservar", 
                                   json={"produto": item["produto"], "quantidade": item["qtd"]})
            if resp.status_code != 200:
                raise HTTPException(status_code=400, detail=resp.json())
    
    return {"id": pedido_id, "status": "criado", "cliente": pedido.cliente}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8001)
