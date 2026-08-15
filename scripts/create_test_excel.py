from pathlib import Path

from openpyxl import Workbook


BASE_DIR = Path(__file__).resolve().parent
OUTPUT_FILE = BASE_DIR / "data" / "clientes.xlsx"


def create_test_excel() -> None:
    """Create the test customer spreadsheet."""

    workbook = Workbook()

    worksheet = workbook.active
    worksheet.title = "Clientes"

    headers = [
        "Nome",
        "CPF",
        "Email",
        "Telefone",
        "Cidade",
        "Estado",
    ]

    worksheet.append(headers)

    clients = [
        [
            "João Silva",
            "529.982.247-25",
            "joao@email.com",
            "(11) 99999-9999",
            "São Paulo",
            "SP",
        ],
        [
            "Maria Santos",
            "111.444.777-35",
            "maria@email.com",
            "(11) 98888-8888",
            "Suzano",
            "SP",
        ],
        [
            "Carlos Oliveira",
            "529.982.247-26",
            "carlos@email.com",
            "(11) 97777-7777",
            "Mogi das Cruzes",
            "SP",
        ],
        [
            "Ana Costa",
            "123.456.789-09",
            "email-invalido",
            "123",
            "São Paulo",
            "SP",
        ],
        [
            "Pedro Almeida",
            "529.982.247-25",
            "pedro@email.com",
            "(11) 96666-6666",
            "São Paulo",
            "SP",
        ],
    ]

    for client in clients:
        worksheet.append(client)

    for cell in worksheet["B"]:
        cell.number_format = "@"

    for cell in worksheet["D"]:
        cell.number_format = "@"

    worksheet.freeze_panes = "A2"

    workbook.save(OUTPUT_FILE)

    print(f"Arquivo criado com sucesso: {OUTPUT_FILE}")


if __name__ == "__main__":
    create_test_excel()