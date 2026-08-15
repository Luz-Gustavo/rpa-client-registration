"""
Excel data access module.

Responsible for reading and preparing customer records
from the input Excel spreadsheet.
"""

from __future__ import annotations

from dataclasses import dataclass
from pathlib import Path

import pandas as pd

from src.config import EXCEL_FILE
from src.utils import normalize_text


REQUIRED_COLUMNS = (
    "Nome",
    "CPF",
    "Email",
    "Telefone",
    "Cidade",
    "Estado",
)


@dataclass(frozen=True)
class Client:
    """
    Represents a customer record loaded from Excel.

    Attributes:
        name: Customer full name.
        cpf: Customer CPF.
        email: Customer email.
        phone: Customer phone number.
        city: Customer city.
        state: Customer state.
    """

    name: str
    cpf: str
    email: str
    phone: str
    city: str
    state: str


class ExcelReaderError(Exception):
    """Raised when the Excel input cannot be processed."""


def read_clients(
    file_path: Path = EXCEL_FILE,
) -> list[Client]:
    """
    Read customer records from an Excel file.

    Args:
        file_path: Path to the Excel file.

    Returns:
        List of Client objects.

    Raises:
        ExcelReaderError: If the file does not exist, cannot be
            read, has missing columns, or contains no records.
    """
    _validate_file_exists(file_path)

    dataframe = _read_dataframe(file_path)

    _validate_columns(dataframe)

    dataframe = _clean_dataframe(dataframe)

    if dataframe.empty:
        raise ExcelReaderError(
            "A planilha não contém registros de clientes."
        )

    return _convert_to_clients(dataframe)


def _validate_file_exists(file_path: Path) -> None:
    """
    Validate that the Excel file exists.

    Args:
        file_path: Excel file path.

    Raises:
        ExcelReaderError: If the file does not exist.
    """
    if not file_path.exists():
        raise ExcelReaderError(
            f"Arquivo Excel não encontrado: {file_path}"
        )

    if not file_path.is_file():
        raise ExcelReaderError(
            f"O caminho informado não é um arquivo: {file_path}"
        )


def _read_dataframe(file_path: Path) -> pd.DataFrame:
    """
    Read the Excel file into a Pandas DataFrame.

    Args:
        file_path: Excel file path.

    Returns:
        DataFrame containing spreadsheet data.

    Raises:
        ExcelReaderError: If Pandas cannot read the file.
    """
    try:
        return pd.read_excel(
            file_path,
            engine="openpyxl",
        )

    except Exception as exc:
        raise ExcelReaderError(
            f"Erro ao ler arquivo Excel: {exc}"
        ) from exc


def _validate_columns(
    dataframe: pd.DataFrame,
) -> None:
    """
    Validate the required spreadsheet columns.

    Args:
        dataframe: DataFrame to validate.

    Raises:
        ExcelReaderError: If required columns are missing.
    """
    columns = {
        str(column).strip()
        for column in dataframe.columns
    }

    missing_columns = [
        column
        for column in REQUIRED_COLUMNS
        if column not in columns
    ]

    if missing_columns:
        missing = ", ".join(missing_columns)

        raise ExcelReaderError(
            f"Colunas obrigatórias ausentes: {missing}"
        )


def _clean_dataframe(
    dataframe: pd.DataFrame,
) -> pd.DataFrame:
    """
    Normalize spreadsheet values.

    Empty cells are converted to empty strings and textual
    values are normalized.

    Args:
        dataframe: Original DataFrame.

    Returns:
        Cleaned DataFrame.
    """
    cleaned = dataframe.copy()

    cleaned.columns = [
        str(column).strip()
        for column in cleaned.columns
    ]

    cleaned = cleaned.fillna("")

    for column in REQUIRED_COLUMNS:
        cleaned[column] = cleaned[column].apply(
            normalize_text
        )

    return cleaned


def _convert_to_clients(
    dataframe: pd.DataFrame,
) -> list[Client]:
    """
    Convert DataFrame rows into Client objects.

    Args:
        dataframe: Cleaned customer DataFrame.

    Returns:
        List of Client objects.
    """
    clients: list[Client] = []

    for row in dataframe.to_dict(orient="records"):
        client = Client(
            name=row["Nome"],
            cpf=row["CPF"],
            email=row["Email"],
            phone=row["Telefone"],
            city=row["Cidade"],
            state=row["Estado"],
        )

        clients.append(client)

    return clients