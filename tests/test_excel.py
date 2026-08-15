"""Unit tests for Excel data processing."""

from pathlib import Path

from src.excel import Client, read_clients


def test_read_clients_returns_client_list() -> None:
    """Excel reader should return a list of Client objects."""
    clients = read_clients()

    assert isinstance(clients, list)
    assert len(clients) == 5
    assert all(isinstance(client, Client) for client in clients)


def test_read_clients_loads_expected_first_client() -> None:
    """Excel reader should correctly load the first client."""
    clients = read_clients()

    first_client = clients[0]

    assert first_client.name == "João Silva"
    assert first_client.cpf == "529.982.247-25"
    assert first_client.email == "joao@email.com"
    assert first_client.city == "São Paulo"
    assert first_client.state == "SP"


def test_read_clients_raises_for_missing_file() -> None:
    """Excel reader should reject a nonexistent file."""
    missing_file = Path("data/arquivo_inexistente.xlsx")

    try:
        read_clients(missing_file)
    except Exception as exc:
        assert "Arquivo Excel não encontrado" in str(exc)
    else:
        raise AssertionError(
            "Expected an exception for a missing Excel file."
        )