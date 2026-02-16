from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import uvicorn

app = FastAPI(title="Estoque Service")

# Estoque simulado em memória
ESTOQUE = {
    "Camisa Azul": 50,
    "Calça Jeans": 30,
    "Tênis Nike": 20,
    "Boné": 100
}

class ReservaRequest(BaseModel):
    produto: str
    quantidade: int

@app.get("/health")
async def health():
    return {"status": "healthy", "service": "estoque-service"}

@app.post("/reservar")
async def reservar_estoque(reserva: ReservaRequest):
    """Reserva itens no estoque"""
    if reserva.produto not in ESTOQUE:
        raise HTTPException(status_code=404, detail="Produto não encontrado")
    
    if ESTOQUE[reserva.produto] < reserva.quantidade:
        raise HTTPException(
            status_code=400, 
            detail=f"Estoque insuficiente. Disponível: {ESTOQUE[reserva.produto]}"
        )
    
    # Decrementa estoque
    ESTOQUE[reserva.produto] -= reserva.quantidade
    
    return {
        "produto": reserva.produto,
        "quantidade_reservada": reserva.quantidade,
        "estoque_restante": ESTOQUE[reserva.produto],
        "status": "reservado_com_sucesso"
    }

@app.get("/estoque/{produto}")
async def consultar_estoque(produto: str):
    disponivel = ESTOQUE.get(produto, 0)
    return {"produto": produto, "estoque_disponivel": disponivel}

if __name__ == "__main__":
    uvicorn.run(app, host="0.0.0.0", port=8003)
