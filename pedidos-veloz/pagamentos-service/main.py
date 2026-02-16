from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import random
import uvicorn

app = FastAPI(title="Pagamentos Service")

class PagamentoRequest(BaseModel):
    pedido_id: str
    valor: float = 0.0

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "pagamentos-service"}

@app.post("/pagamentos")
async def processar_pagamento(pagamento: PagamentoRequest):
    """Simula gateway de pagamento (90% aprovação)"""
    
    # Simula falha ocasional
    if random.random() < 0.1:
        raise HTTPException(400, detail="Pagamento recusado pelo banco")
    
    return {
        "pedido_id": pagamento.pedido_id,
        "valor": pagamento.valor,
        "status": "aprovado",
        "transacao_id": f"txn-{random.randint(1000,9999)}",
        "message": "Pagamento aprovado"
    }

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8002)
