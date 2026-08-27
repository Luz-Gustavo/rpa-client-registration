from unittest.mock import MagicMock

from src.excel import Client
from src.processor import ClientBatchProcessor


def create_client(
    name: str = "João Silva",
    cpf: str = "529.982.247-25",
    email: str = "joao@email.com",
    phone: str = "(11) 99999-9999",
    city: str = "São Paulo",
    state: str = "SP",
) -> Client:
    """Create a valid client for testing."""
    return Client(
        name=name,
        cpf=cpf,
        email=email,
        phone=phone,
        city=city,
        state=state,
    )


def test_process_valid_client() -> None:
    """Valid clients should be successfully registered."""
    bot = MagicMock()
    bot.driver = None

    processor = ClientBatchProcessor(bot=bot)

    client = create_client()

    result = processor.process([client])

    assert result.total == 1
    assert result.successful == 1
    assert result.failed == 0

    assert result.results[0].status == "success"
    assert result.results[0].message == "Cliente cadastrado com sucesso."

    bot.start.assert_called_once()
    bot.register_client.assert_called_once_with(client)
    bot.close.assert_called_once()


def test_process_invalid_client_without_automation() -> None:
    """Invalid clients should not be sent to Selenium."""
    bot = MagicMock()
    bot.driver = None

    processor = ClientBatchProcessor(bot=bot)

    client = create_client(
        cpf="529.982.247-26",
    )

    result = processor.process([client])

    assert result.total == 1
    assert result.successful == 0
    assert result.failed == 1

    assert result.results[0].status == "error"
    assert "CPF inválido." in result.results[0].message

    bot.start.assert_not_called()
    bot.register_client.assert_not_called()
    bot.close.assert_called_once()


def test_process_duplicate_cpf() -> None:
    """Duplicate CPFs should be rejected during the same batch."""
    bot = MagicMock()
    bot.driver = None

    processor = ClientBatchProcessor(bot=bot)

    first_client = create_client(
        name="João Silva",
        cpf="529.982.247-25",
    )

    second_client = create_client(
        name="Pedro Almeida",
        cpf="529.982.247-25",
    )

    result = processor.process(
        [first_client, second_client],
    )

    assert result.total == 2
    assert result.successful == 1
    assert result.failed == 1

    assert result.results[0].status == "success"
    assert result.results[1].status == "error"
    assert result.results[1].message == (
        "CPF duplicado na execução."
    )

    assert bot.register_client.call_count == 1
    bot.register_client.assert_called_once_with(first_client)
    bot.close.assert_called_once()


def test_batch_processing_continues_after_invalid_client() -> None:
    """Processing should continue after an invalid client."""
    bot = MagicMock()
    bot.driver = None

    processor = ClientBatchProcessor(bot=bot)

    valid_client = create_client()

    invalid_client = create_client(
        name="Carlos Oliveira",
        cpf="529.982.247-26",
    )

    result = processor.process(
        [invalid_client, valid_client],
    )

    assert result.total == 2
    assert result.successful == 1
    assert result.failed == 1

    assert result.results[0].status == "error"
    assert result.results[1].status == "success"

    bot.register_client.assert_called_once_with(valid_client)
    bot.close.assert_called_once()