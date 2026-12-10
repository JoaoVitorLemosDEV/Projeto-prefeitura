import re
import sys
from decimal import Decimal

import pandas as pd
from sqlalchemy import select

from .database import SessionLocal, engine, Base
from .models import Registro, StatusRegistro

COLUNAS = [
    "id_externo", "nome_completo", "cpf", "email", "telefone", "data_cadastro",
    "valor_despesa", "status", "cep", "logradouro", "numero", "bairro",
    "cidade", "uf",
]


def so_digitos(valor) -> str:
    return re.sub(r"\D", "", str(valor))


def cpf_valido(cpf: str) -> bool:
    if len(cpf) != 11 or cpf == cpf[0] * 11:
        return False
    for i in (9, 10):
        soma = sum(int(cpf[n]) * (i + 1 - n) for n in range(i))
        digito = (soma * 10 % 11) % 10
        if digito != int(cpf[i]):
            return False
    return True


def ler_planilha(caminho: str) -> pd.DataFrame:
    if caminho.endswith(".ods"):
        df = pd.read_excel(caminho, engine="odf", dtype=str)
    elif caminho.endswith((".xlsx", ".xlsm")):
        df = pd.read_excel(caminho, dtype=str)
    else:
        df = pd.read_csv(caminho, dtype=str)
    df.columns = [c.strip().lower() for c in df.columns]
    faltando = set(COLUNAS) - set(df.columns)
    if faltando:
        raise ValueError(f"Colunas ausentes na planilha: {sorted(faltando)}")
    return df[COLUNAS]


def limpar_linha(linha: pd.Series) -> dict:
    cpf = so_digitos(linha["cpf"])
    if not cpf_valido(cpf):
        raise ValueError(f"CPF inválido: {linha['cpf']}")

    status = str(linha["status"]).strip().capitalize()
    status_enum = StatusRegistro(status)  

    return {
        "id_externo": int(linha["id_externo"]),
        "nome_completo": str(linha["nome_completo"]).strip().title(),
        "cpf": cpf,
        "email": str(linha["email"]).strip().lower(),
        "telefone": so_digitos(linha["telefone"]) or None,
        "data_cadastro": pd.to_datetime(linha["data_cadastro"]).date(),
        "valor_despesa": Decimal(str(linha["valor_despesa"]).replace(",", ".")),
        "status": status_enum,
        "cep": so_digitos(linha["cep"]),
        "logradouro": str(linha["logradouro"]).strip(),
        "numero": str(linha["numero"]).strip(),
        "bairro": str(linha["bairro"]).strip(),
        "cidade": str(linha["cidade"]).strip(),
        "uf": str(linha["uf"]).strip().upper(),
    }


def importar(caminho: str) -> None:
    Base.metadata.create_all(engine)
    df = ler_planilha(caminho)

    inseridos, atualizados, erros = 0, 0, []

    with SessionLocal() as db:
        for idx, linha in df.iterrows():
            num_linha = idx + 2  
            try:
                dados = limpar_linha(linha)
            except Exception as e:
                erros.append((num_linha, str(e)))
                continue

            existente = db.scalar(select(Registro).where(Registro.cpf == dados["cpf"]))
            if existente:
                for campo, valor in dados.items():
                    setattr(existente, campo, valor)
                atualizados += 1
            else:
                db.add(Registro(**dados))
                inseridos += 1

        db.commit()

    print(f"Inseridos: {inseridos} | Atualizados: {atualizados} | Com erro: {len(erros)}")
    for num_linha, msg in erros:
        print(f"  Linha {num_linha}: {msg}")


if __name__ == "__main__":
    if len(sys.argv) != 2:
        print("Uso: python -m app.importador caminho/da/planilha.ods")
        sys.exit(1)
    importar(sys.argv[1])