from __future__ import annotations

import os
from typing import List, Optional

from fastapi import Depends, FastAPI, HTTPException, Response
from fastapi.middleware.cors import CORSMiddleware
from pydantic import BaseModel, Field, validator
from dotenv import load_dotenv

from airtable_client import AirtableClient, AirtableError

load_dotenv()

ALLOWED_CATEGORIES = {"Fruta", "Legume", "Verdura"}


class ProdutoBase(BaseModel):
    titulo: str = Field(..., min_length=5)
    descricao: str = Field(..., min_length=10)
    categoria: str
    preco: float = Field(..., gt=0)
    unidade_medida: str = Field(..., min_length=1)
    estoque: int = Field(..., ge=0)
    produtor: str = Field(..., min_length=3)

    @validator("categoria")
    def categoria_valida(cls, value: str) -> str:
        if value not in ALLOWED_CATEGORIES:
            raise ValueError(f"Categoria inválida. Use: {', '.join(ALLOWED_CATEGORIES)}")
        return value


class ProdutoCreate(ProdutoBase):
    pass


class ProdutoUpdate(BaseModel):
    titulo: Optional[str] = Field(None, min_length=5)
    descricao: Optional[str] = Field(None, min_length=10)
    categoria: Optional[str]
    preco: Optional[float] = Field(None, gt=0)
    unidade_medida: Optional[str]
    estoque: Optional[int] = Field(None, ge=0)
    produtor: Optional[str] = Field(None, min_length=3)

    @validator("categoria")
    def categoria_valida(cls, value: Optional[str]) -> Optional[str]:
        if value is not None and value not in ALLOWED_CATEGORIES:
            raise ValueError(f"Categoria inválida. Use: {', '.join(ALLOWED_CATEGORIES)}")
        return value


class Produto(ProdutoBase):
    id: str


class ValidacaoResponse(BaseModel):
    valido: bool
    erros: List[str] = []


app = FastAPI(title="GreenEats Produtos API", version="1.0.0")

app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)


def get_client() -> AirtableClient:
    try:
        return AirtableClient.from_env()
    except AirtableError as exc:
        raise HTTPException(status_code=500, detail=str(exc)) from exc


@app.post("/validar-produto", response_model=ValidacaoResponse)
def validar_produto(produto: ProdutoCreate) -> ValidacaoResponse:
    # Se o objeto passou pelos validadores, está ok
    return ValidacaoResponse(valido=True, erros=[])


@app.get("/produtos", response_model=List[Produto])
def listar_produtos(client: AirtableClient = Depends(get_client)) -> List[Produto]:
    try:
        return client.list_products()
    except AirtableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.post("/produtos", response_model=Produto, status_code=201)
def criar_produto(produto: ProdutoCreate, client: AirtableClient = Depends(get_client)) -> Produto:
    try:
        return client.create_product(produto.dict())
    except AirtableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.get("/produtos/{produto_id}", response_model=Produto)
def obter_produto(produto_id: str, client: AirtableClient = Depends(get_client)) -> Produto:
    try:
        return client.get_product(produto_id)
    except AirtableError as exc:
        raise HTTPException(status_code=404, detail=str(exc)) from exc


@app.put("/produtos/{produto_id}", response_model=Produto)
def substituir_produto(produto_id: str, produto: ProdutoCreate, client: AirtableClient = Depends(get_client)) -> Produto:
    try:
        return client.update_product(produto_id, produto.dict(), partial=False)
    except AirtableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.patch("/produtos/{produto_id}", response_model=Produto)
def atualizar_parcial(produto_id: str, produto: ProdutoUpdate, client: AirtableClient = Depends(get_client)) -> Produto:
    if not produto.dict(exclude_unset=True):
        raise HTTPException(status_code=400, detail="Nenhum campo enviado para atualização")
    try:
        return client.update_product(produto_id, produto.dict(exclude_unset=True), partial=True)
    except AirtableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc


@app.delete("/produtos/{produto_id}", status_code=204, response_class=Response)
def apagar_produto(produto_id: str, client: AirtableClient = Depends(get_client)) -> Response:
    try:
        client.delete_product(produto_id)
    except AirtableError as exc:
        raise HTTPException(status_code=502, detail=str(exc)) from exc
    return Response(status_code=204)


@app.get("/health")
def health_check() -> dict:
    return {"status": "ok", "env": os.getenv("ENV", "local")}
