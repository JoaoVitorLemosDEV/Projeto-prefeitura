from fastapi import Depends, HTTPException, status
from fastapi.security import HTTPAuthorizationCredentials, HTTPBearer
from jose import JWTError
from sqlalchemy.orm import Session

from .database import get_db
from .models import Perfil, Usuario
from .security import decodificar_token

bearer = HTTPBearer()


def usuario_atual(
    cred: HTTPAuthorizationCredentials = Depends(bearer),
    db: Session = Depends(get_db),
) -> Usuario:
    erro = HTTPException(status.HTTP_401_UNAUTHORIZED, "Token inválido ou expirado")
    try:
        usuario_id = int(decodificar_token(cred.credentials)["sub"])
    except (JWTError, KeyError, ValueError):
        raise erro
    usuario = db.get(Usuario, usuario_id)
    if not usuario or not usuario.ativo:
        raise erro
    return usuario


def exigir_perfil(*perfis: Perfil):
    def verificador(usuario: Usuario = Depends(usuario_atual)) -> Usuario:
        if usuario.perfil not in perfis:
            raise HTTPException(status.HTTP_403_FORBIDDEN, "Sem permissão")
        return usuario

    return verificador