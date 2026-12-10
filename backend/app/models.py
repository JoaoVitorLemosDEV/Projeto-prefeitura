import enum
from datetime import datetime, date
from decimal import Decimal

from sqlalchemy import (
    String, Integer, Numeric, Date, DateTime, Boolean, Enum, ForeignKey, Text, func
)
from sqlalchemy.orm import Mapped, mapped_column, relationship

from .database import Base


class StatusRegistro(str, enum.Enum):
    PAGO = "Pago"
    PENDENTE = "Pendente"
    CANCELADO = "Cancelado"


class Perfil(str, enum.Enum):
    ADMIN = "admin"
    OPERADOR = "operador"
    LEITOR = "leitor"


class Registro(Base):
    __tablename__ = "registros"

    id: Mapped[int] = mapped_column(primary_key=True)
    id_externo: Mapped[int | None] = mapped_column(Integer, unique=True, index=True)
    nome_completo: Mapped[str] = mapped_column(String(200), index=True)
    cpf: Mapped[str] = mapped_column(String(11), unique=True, index=True)  
    email: Mapped[str] = mapped_column(String(200), index=True)
    telefone: Mapped[str | None] = mapped_column(String(11))  
    data_cadastro: Mapped[date] = mapped_column(Date)
    valor_despesa: Mapped[Decimal] = mapped_column(Numeric(12, 2))
    status: Mapped[StatusRegistro] = mapped_column(Enum(StatusRegistro))
    cep: Mapped[str] = mapped_column(String(8))  
    logradouro: Mapped[str] = mapped_column(String(200))
    numero: Mapped[str] = mapped_column(String(20))
    bairro: Mapped[str] = mapped_column(String(100))
    cidade: Mapped[str] = mapped_column(String(100), index=True)
    uf: Mapped[str] = mapped_column(String(2))

    criado_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())
    atualizado_em: Mapped[datetime] = mapped_column(
        DateTime, server_default=func.now(), onupdate=func.now()
    )


class Usuario(Base):
    __tablename__ = "usuarios"

    id: Mapped[int] = mapped_column(primary_key=True)
    email: Mapped[str] = mapped_column(String(200), unique=True, index=True)
    senha_hash: Mapped[str] = mapped_column(String(200))
    nome: Mapped[str] = mapped_column(String(200))
    perfil: Mapped[Perfil] = mapped_column(Enum(Perfil), default=Perfil.LEITOR)
    ativo: Mapped[bool] = mapped_column(Boolean, default=True)
    criado_em: Mapped[datetime] = mapped_column(DateTime, server_default=func.now())


class TokenRecuperacao(Base):
    __tablename__ = "tokens_recuperacao"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int] = mapped_column(ForeignKey("usuarios.id"))
    token_hash: Mapped[str] = mapped_column(String(200), index=True)
    expira_em: Mapped[datetime] = mapped_column(DateTime)
    usado: Mapped[bool] = mapped_column(Boolean, default=False)


class LogAuditoria(Base):
    __tablename__ = "logs_auditoria"

    id: Mapped[int] = mapped_column(primary_key=True)
    usuario_id: Mapped[int | None] = mapped_column(ForeignKey("usuarios.id"))
    acao: Mapped[str] = mapped_column(String(30), index=True)  
    entidade: Mapped[str] = mapped_column(String(50))
    entidade_id: Mapped[int | None] = mapped_column(Integer)
    detalhes: Mapped[str | None] = mapped_column(Text)  
    ip: Mapped[str | None] = mapped_column(String(45))
    data_hora: Mapped[datetime] = mapped_column(DateTime, server_default=func.now(), index=True)

    usuario: Mapped["Usuario | None"] = relationship()