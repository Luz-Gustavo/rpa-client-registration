from pathlib import Path
from unittest.mock import MagicMock, patch

import pytest

from src.automation import AutomationError, ClientRegistrationBot
from src.excel import Client


def create_client() -> Client:
    """Create a valid client for testing."""
    return Client(
        name="João Silva",
        cpf="529.982.247-25",
        email="joao@email.com",
        phone="(11) 99999-9999",
        city="São Paulo",
        state="SP",
    )


def test_bot_initial_state() -> None:
    """Bot should start without browser or wait instance."""
    bot = ClientRegistrationBot()

    assert bot.driver is None
    assert bot.wait is None


def test_close_without_browser() -> None:
    """Closing an inactive bot should not raise an exception."""
    bot = ClientRegistrationBot()

    bot.close()

    assert bot.driver is None
    assert bot.wait is None


def test_register_client_without_browser() -> None:
    """Registering without starting the browser should fail."""
    bot = ClientRegistrationBot()

    with pytest.raises(
        AutomationError,
        match="Navegador não foi iniciado.",
    ):
        bot.register_client(create_client())


def test_fill_form() -> None:
    """All client fields should be filled and state selected."""
    bot = ClientRegistrationBot()

    bot.driver = MagicMock()
    bot.wait = MagicMock()

    elements = {
        "nome": MagicMock(),
        "cpf": MagicMock(),
        "email": MagicMock(),
        "telefone": MagicMock(),
        "cidade": MagicMock(),
        "estado": MagicMock(),
    }

    bot._wait_for_element = MagicMock(
        side_effect=lambda element_id: elements[element_id]
    )

    with patch(
        "src.automation.Select"
    ) as select_mock:
        client = create_client()

        bot._fill_form(client)

        elements["nome"].clear.assert_called_once()
        elements["nome"].send_keys.assert_called_once_with(
            "João Silva"
        )

        elements["cpf"].send_keys.assert_called_once_with(
            "529.982.247-25"
        )

        elements["email"].send_keys.assert_called_once_with(
            "joao@email.com"
        )

        elements["telefone"].send_keys.assert_called_once_with(
            "(11) 99999-9999"
        )

        elements["cidade"].send_keys.assert_called_once_with(
            "São Paulo"
        )

        select_mock.assert_called_once_with(
            elements["estado"]
        )

        select_mock.return_value.select_by_value.assert_called_once_with(
            "SP"
        )


def test_submit_form() -> None:
    """Registration button should be clicked."""
    bot = ClientRegistrationBot()

    button = MagicMock()
    bot._wait_for_element = MagicMock(
        return_value=button
    )

    bot._submit_form()

    button.click.assert_called_once()


def test_take_screenshot() -> None:
    """Screenshot should be saved using the client name."""
    bot = ClientRegistrationBot()
    bot.driver = MagicMock()

    with patch(
        "src.automation.SCREENSHOTS_DIR",
        Path("screenshots"),
    ), patch(
        "src.automation.get_timestamp",
        return_value="20260904_082500",
    ):
        path = bot._take_screenshot("João Silva")

    assert path.name == "20260904_082500_João_Silva.png"
    bot.driver.save_screenshot.assert_called_once_with(
        str(path)
    )


def test_handle_automation_failure() -> None:
    """Automation failures should become AutomationError."""
    bot = ClientRegistrationBot()

    bot._take_screenshot = MagicMock(
        return_value=Path(
            "screenshots/20260904_082500_João_Silva.png"
        )
    )

    original_error = TimeoutError("Timeout")

    with pytest.raises(
        AutomationError,
        match="Falha no cadastro do cliente 'João Silva'.",
    ) as exc_info:
        bot._handle_automation_failure(
            create_client(),
            original_error,
        )

    assert exc_info.value.__cause__ is original_error
    bot._take_screenshot.assert_called_once_with(
        "João Silva"
    )


def test_context_manager() -> None:
    """Context manager should start and close the bot."""
    bot = ClientRegistrationBot()

    bot.start = MagicMock()
    bot.close = MagicMock()

    with bot as returned_bot:
        assert returned_bot is bot

    bot.start.assert_called_once()
    bot.close.assert_called_once()