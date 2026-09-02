"""Selenium automation for client registration."""

from __future__ import annotations

import logging
from pathlib import Path

from selenium import webdriver
from selenium.common.exceptions import (
    NoSuchElementException,
    TimeoutException,
    WebDriverException,
)
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.support.ui import Select, WebDriverWait

from src.config import HTML_FILE, SCREENSHOTS_DIR, settings
from src.excel import Client
from src.utils import get_timestamp


logger = logging.getLogger(__name__)


class AutomationError(Exception):
    """Raised when an automation operation fails."""


class ClientRegistrationBot:
    """Automate client registration through the web form."""

    def __init__(self) -> None:
        """Initialize the automation bot."""
        self.driver: webdriver.Chrome | None = None
        self.wait: WebDriverWait | None = None

    def start(self) -> None:
        """Start the Chrome browser and open the registration form."""
        try:
            options = Options()

            if settings.headless:
                options.add_argument("--headless=new")

            options.add_argument("--start-maximized")

            self.driver = webdriver.Chrome(options=options)
            self.wait = WebDriverWait(
                self.driver,
                settings.timeout,
            )

            logger.info("Chrome iniciado com sucesso.")

            self.open_form()

        except WebDriverException as exc:
            logger.exception("Erro ao iniciar o Chrome.")
            raise AutomationError(
                "Não foi possível iniciar o navegador."
            ) from exc

    def open_form(self) -> None:
        """Open the local registration form."""
        if self.driver is None:
            raise AutomationError("Navegador não foi iniciado.")

        if not HTML_FILE.exists():
            raise AutomationError(
                f"Formulário não encontrado: {HTML_FILE}"
            )

        form_url = HTML_FILE.resolve().as_uri()

        logger.info("Abrindo formulário: %s", form_url)

        try:
            self.driver.get(form_url)

            self._wait_for_element("nome")

            logger.info("Formulário carregado com sucesso.")

        except TimeoutException as exc:
            logger.exception("Formulário não carregou corretamente.")
            raise AutomationError(
                "Tempo excedido ao carregar o formulário."
            ) from exc

    def register_client(self, client: Client) -> None:
        """
        Register a client through the web form.

        Args:
            client: Client data to register.

        Raises:
            AutomationError: If the registration fails.
        """
        if self.driver is None:
            raise AutomationError("Navegador não foi iniciado.")

        logger.info(
            "Iniciando cadastro do cliente: %s",
            client.name,
        )

        try:
            self._fill_form(client)
            self._submit_form()
            self._wait_for_success()

            logger.info(
                "Cliente cadastrado com sucesso: %s",
                client.name,
            )

        except (
            TimeoutException,
            NoSuchElementException,
            WebDriverException,
        ) as exc:
            self._handle_automation_failure(
                client,
                exc,
            )

    def _handle_automation_failure(
        self,
        client: Client,
        error: Exception,
    ) -> None:
        """
        Handle an automation failure by capturing evidence and logging it.

        Args:
            client: Client being processed.
            error: Original automation exception.

        Raises:
            AutomationError: Always raised after handling the failure.
        """
        screenshot_path: Path | None = None

        try:
            screenshot_path = self._take_screenshot(
                client.name,
            )

        except Exception:
            logger.exception(
                "Não foi possível capturar screenshot "
                "do cliente '%s'.",
                client.name,
            )

        if screenshot_path is not None:
            logger.error(
                "Falha na automação do cliente '%s'. "
                "Screenshot: %s",
                client.name,
                screenshot_path,
            )
        else:
            logger.error(
                "Falha na automação do cliente '%s'. "
                "Screenshot indisponível.",
                client.name,
            )

        raise AutomationError(
            f"Falha no cadastro do cliente '{client.name}'."
        ) from error

    def _fill_form(self, client: Client) -> None:
        """Fill all registration form fields."""
        text_fields = {
            "nome": client.name,
            "cpf": client.cpf,
            "email": client.email,
            "telefone": client.phone,
            "cidade": client.city,
        }

        for field_id, value in text_fields.items():
            logger.debug(
                "Preenchendo campo '%s'.",
                field_id,
            )

            element = self._wait_for_element(field_id)
            element.clear()
            element.send_keys(value)

        logger.debug("Selecionando estado '%s'.", client.state)

        state_element = self._wait_for_element("estado")
        Select(state_element).select_by_value(client.state)

    def _submit_form(self) -> None:
        """Click the registration button."""
        button = self._wait_for_element("btn-cadastrar")
        button.click()

    def _wait_for_success(self) -> None:
        """Wait for the successful registration message."""
        self._wait_for_element("success-message")

        if self.driver is None:
            raise AutomationError("Navegador não foi iniciado.")

        WebDriverWait(
            self.driver,
            settings.timeout,
        ).until(
            EC.visibility_of_element_located(
                (By.ID, "success-message")
            )
        )

    def _wait_for_element(self, element_id: str):
        """Wait until an element is present in the page."""
        if self.driver is None or self.wait is None:
            raise AutomationError("Navegador não foi iniciado.")

        return self.wait.until(
            EC.presence_of_element_located(
                (By.ID, element_id)
            )
        )

    def _take_screenshot(self, client_name: str) -> Path:
        """Capture a screenshot after an automation failure."""
        if self.driver is None:
            raise AutomationError("Navegador não foi iniciado.")

        SCREENSHOTS_DIR.mkdir(
            parents=True,
            exist_ok=True,
        )

        safe_name = "".join(
            character
            if character.isalnum()
            else "_"
            for character in client_name
        )

        screenshot_path = (
            SCREENSHOTS_DIR
            / f"{get_timestamp()}_{safe_name}.png"
        )

        self.driver.save_screenshot(str(screenshot_path))

        return screenshot_path

    def close(self) -> None:
        """Close the browser."""
        if self.driver is not None:
            self.driver.quit()
            self.driver = None
            self.wait = None

            logger.info("Chrome encerrado.")

    def __enter__(self) -> "ClientRegistrationBot":
        """Start the bot when entering a context manager."""
        self.start()
        return self

    def __exit__(
        self,
        exc_type,
        exc_value,
        traceback,
    ) -> None:
        """Close the browser when leaving a context manager."""
        self.close()