from sqlalchemy import select

from .database import Base, SessionLocal, engine
from .models import Perfil, Usuario
from .security import hash_senha


def main() -> None:
    Base.metadata.create_all(engine)

    nome = input("Nome: ").strip()
    email = input("E-mail: ").strip().lower()
    senha = input("Senha (mínimo 8 caracteres): ")

    if len(senha) < 8 or len(senha.encode("utf-8")) > 72:
        print("A senha precisa ter de 8 caracteres até 72 bytes.")
        return
    if senha != input("Repita a senha: "):
        print("As senhas não conferem.")
        return

    with SessionLocal() as db:
        if db.scalar(select(Usuario).where(Usuario.email == email)):
            print("Já existe um usuário com esse e-mail.")
            return
        db.add(
            Usuario(
                nome=nome,
                email=email,
                senha_hash=hash_senha(senha),
                perfil=Perfil.ADMIN,
            )
        )
        db.commit()

    print("Administrador criado.")


if __name__ == "__main__":
    main()