from pydantic import BaseModel, ConfigDict, EmailStr

from .models import Perfil


class LoginIn(BaseModel):
    email: EmailStr
    senha: str


class TokenOut(BaseModel):
    access_token: str
    token_type: str = "bearer"
    nome: str
    perfil: Perfil


class UsuarioOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    email: str
    nome: str
    perfil: Perfil
    ativo: bool