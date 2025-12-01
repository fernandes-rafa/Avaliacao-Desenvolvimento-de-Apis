# ============================================================
# API DE FILA DE ATENDIMENTO – FASTAPI
# ------------------------------------------------------------
# Este projeto simula um totem de atendimento presencial,
# permitindo:
# - Inserir clientes
# - Listar a fila
# - Consultar um cliente específico
# - Avançar a fila (atender o primeiro)
# - Remover um cliente da fila
#
# A fila possui dois tipos de atendimento:
# N = Normal
# P = Prioritário (entra antes dos normais)
#
# O código é totalmente compatível com Pydantic 2 e FastAPI.
# ============================================================

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from datetime import datetime
from typing import List   # <<< CORREÇÃO IMPORTANTE

# ============================================================
# INICIALIZAÇÃO DA API
# ============================================================

app = FastAPI(
    title="API da Fila de Atendimento",
    description="Gerenciamento de fila com prioridade (N/P).",
    version="1.0"
)

# ============================================================
# MODELOS DE DADOS
# ============================================================

class ClienteEntrada(BaseModel):
    nome: str = Field(..., max_length=20, description="Nome do cliente (máx. 20 caracteres)")
    tipo: str = Field(..., pattern="^(N|P)$", description="N = Normal, P = Prioritário")


class ClienteFila(BaseModel):
    cliente_id: int
    nome: str
    tipo: str
    data_chegada: str
    posicao: int
    atendido: bool


# ============================================================
# BANCO DE DADOS EM MEMÓRIA
# ============================================================

fila: List[ClienteFila] = []   # <<< CORRIGIDO
proximo_id = 1


# ============================================================
# FUNÇÃO: ATUALIZAR POSIÇÕES
# ============================================================

def atualizar_posicoes():
    for i, cliente in enumerate(fila):
        cliente.posicao = i + 1


# ============================================================
# DADOS INICIAIS
# ============================================================

def carregar_dados_iniciais():
    global proximo_id

    dados = [
        ("Maria", "N"),
        ("João",  "P"),
        ("Ana",   "N")
    ]

    for nome, tipo in dados:
        novo = ClienteFila(
            cliente_id=proximo_id,
            nome=nome,
            tipo=tipo,
            data_chegada=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
            posicao=0,
            atendido=False
        )
        proximo_id += 1
        fila.append(novo)

    atualizar_posicoes()


carregar_dados_iniciais()


# ============================================================
# ENDPOINT 1 — GET /fila
# ============================================================

@app.get("/fila", response_model=List[ClienteFila])   # <<< CORRIGIDO
def listar_fila():
    return fila


# ============================================================
# ENDPOINT 2 — GET /fila/{cliente_id}
# ============================================================

@app.get("/fila/{cliente_id}", response_model=ClienteFila)
def obter_cliente(cliente_id: int):
    for cliente in fila:
        if cliente.cliente_id == cliente_id:
            return cliente
    raise HTTPException(status_code=404, detail="Cliente não encontrado.")


# ============================================================
# ENDPOINT 3 — POST /fila
# ============================================================

@app.post("/fila", response_model=ClienteFila)
def inserir_cliente(dados: ClienteEntrada):
    global proximo_id

    novo = ClienteFila(
        cliente_id=proximo_id,
        nome=dados.nome,
        tipo=dados.tipo,
        data_chegada=datetime.now().strftime("%Y-%m-%d %H:%M:%S"),
        posicao=0,
        atendido=False
    )
    proximo_id += 1

    if dados.tipo == "P":
        index = 0
        while index < len(fila) and fila[index].tipo == "P":
            index += 1
        fila.insert(index, novo)
    else:
        fila.append(novo)

    atualizar_posicoes()
    return novo


# ============================================================
# ENDPOINT 4 — PUT /fila
# ============================================================

@app.put("/fila")
def avancar_fila():

    if not fila:
        return {"mensagem": "Fila vazia."}

    fila[0].atendido = True
    fila.pop(0)

    atualizar_posicoes()

    return {"mensagem": "Primeiro cliente atendido e fila avançada."}


# ============================================================
# ENDPOINT 5 — DELETE /fila/{cliente_id}
# ============================================================

@app.delete("/fila/{cliente_id}")
def remover_cliente(cliente_id: int):

    for index, cliente in enumerate(fila):
        if cliente.cliente_id == cliente_id:
            fila.pop(index)
            atualizar_posicoes()
            return {"mensagem": "Cliente removido com sucesso."}

    raise HTTPException(status_code=404, detail="Cliente não encontrado.")
