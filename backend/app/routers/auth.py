from fastapi import APIRouter, Depends, HTTPException, Request, status
from sqlalchemy import select
from sqlalchemy.orm import Session

from ..auditoria import registrar
from ..database import get_db
from ..deps import usuario_atual
from ..models import Usuario
from ..schemas import LoginIn, TokenOut, UsuarioOut
from ..security import criar_token, verificar_senha

router = APIRouter(prefix="/auth", tags=["auth"])


@router.post("/login", response_model=TokenOut)
def login(dados: LoginIn, request: Request, db: Session = Depends(get_db)):
    email = dados.email.strip().lower()
    usuario = db.scalar(select(Usuario).where(Usuario.email == email))

    if (
        not usuario
        or not usuario.ativo
        or not verificar_senha(dados.senha, usuario.senha_hash)
    ):
        registrar(
            db, None, "LOGIN_FALHOU", "usuario",
            usuario.id if usuario else None, f"email={email}", request,
        )
        raise HTTPException(
            status.HTTP_401_UNAUTHORIZED, "E-mail ou senha incorretos"
        )

    registrar(db, usuario.id, "LOGIN", "usuario", usuario.id, None, request)
    return TokenOut(
        access_token=criar_token(usuario.id),
        nome=usuario.nome,
        perfil=usuario.perfil,
    )


@router.get("/me", response_model=UsuarioOut)
def me(usuario: Usuario = Depends(usuario_atual)):
    return usuario