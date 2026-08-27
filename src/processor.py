"""
Batch processing module for client registration.

Coordinates Excel records, business validation and Selenium
automation without coupling the individual responsibilities.
"""

from __future__ import annotations

import logging
from dataclasses import dataclass
from datetime import datetime

from src.automation import AutomationError, ClientRegistrationBot
from src.excel import Client
from src.validation import validate_client
from src.utils import only_digits


logger = logging.getLogger(__name__)


@dataclass(frozen=True)
class ClientProcessingResult:
    """
    Represents the processing result of a single client.

    Attributes:
        client: Client processed.
        status: Processing status.
        message: Processing result description.
        timestamp: Time when processing finished.
    """

    client: Client
    status: str
    message: str
    timestamp: datetime


@dataclass(frozen=True)
class BatchProcessingResult:
    """
    Represents the result of a complete batch execution.

    Attributes:
        started_at: Batch start time.
        finished_at: Batch finish time.
        results: Individual client processing results.
    """

    started_at: datetime
    finished_at: datetime
    results: tuple[ClientProcessingResult, ...]

    @property
    def total(self) -> int:
        """Return the total number of processed clients."""
        return len(self.results)

    @property
    def successful(self) -> int:
        """Return the number of successfully registered clients."""
        return sum(
            result.status == "success"
            for result in self.results
        )

    @property
    def failed(self) -> int:
        """Return the number of failed clients."""
        return sum(
            result.status == "error"
            for result in self.results
        )


class ClientBatchProcessor:
    """Process multiple clients through validation and automation."""

    def __init__(
        self,
        bot: ClientRegistrationBot | None = None,
    ) -> None:
        """
        Initialize the batch processor.

        Args:
            bot: Optional automation bot. A new bot is created when
                one is not provided.
        """
        self.bot = bot or ClientRegistrationBot()

    def process(
        self,
        clients: list[Client],
    ) -> BatchProcessingResult:
        """
        Process all clients in the provided list.

        Invalid records and automation failures are recorded without
        interrupting the processing of subsequent clients.

        Args:
            clients: Clients to process.

        Returns:
            Complete batch processing result.
        """
        started_at = datetime.now()
        results: list[ClientProcessingResult] = []
        processed_cpfs: set[str] = set()

        logger.info(
            "Iniciando processamento em lote. Total de clientes: %d",
            len(clients),
        )

        try:
            for client in clients:
                result = self._process_client(
                    client,
                    processed_cpfs,
                )

                results.append(result)

                if result.status == "success":
                    processed_cpfs.add(
                        only_digits(client.cpf)
                    )

        finally:
            self.bot.close()

        finished_at = datetime.now()

        batch_result = BatchProcessingResult(
            started_at=started_at,
            finished_at=finished_at,
            results=tuple(results),
        )

        logger.info(
            "Processamento finalizado. Total: %d | "
            "Sucesso: %d | Erros: %d",
            batch_result.total,
            batch_result.successful,
            batch_result.failed,
        )

        return batch_result

    def _process_client(
        self,
        client: Client,
        processed_cpfs: set[str],
    ) -> ClientProcessingResult:
        """
        Process a single client.

        Validation occurs before Selenium automation.

        Args:
            client: Client to process.
            processed_cpfs: CPFs successfully processed in this batch.

        Returns:
            Processing result for the client.
        """
        timestamp = datetime.now()

        logger.info(
            "Processando cliente: %s",
            client.name,
        )

        validation_errors = validate_client(
            client.name,
            client.cpf,
            client.email,
            client.phone,
            client.city,
            client.state,
        )

        if validation_errors:
            message = "; ".join(validation_errors)

            logger.warning(
                "Cliente inválido: %s | Motivo: %s",
                client.name,
                message,
            )

            return ClientProcessingResult(
                client=client,
                status="error",
                message=message,
                timestamp=timestamp,
            )

        normalized_cpf = only_digits(client.cpf)

        if normalized_cpf in processed_cpfs:
            message = "CPF duplicado na execução."

            logger.warning(
                "Cliente ignorado por duplicidade: %s | CPF: %s",
                client.name,
                client.cpf,
            )

            return ClientProcessingResult(
                client=client,
                status="error",
                message=message,
                timestamp=timestamp,
            )

        try:
            if self.bot.driver is None:
                self.bot.start()

            self.bot.register_client(client)

            logger.info(
                "Cliente processado com sucesso: %s",
                client.name,
            )

            return ClientProcessingResult(
                client=client,
                status="success",
                message="Cliente cadastrado com sucesso.",
                timestamp=datetime.now(),
            )

        except AutomationError as exc:
            logger.error(
                "Falha na automação do cliente '%s': %s",
                client.name,
                exc,
            )

            return ClientProcessingResult(
                client=client,
                status="error",
                message=str(exc),
                timestamp=datetime.now(),
            )