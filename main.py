"""
Application entry point for RPA Client Registration.
"""

import logging

from src.excel import read_clients
from src.processor import ClientBatchProcessor
from src.report import ExcelReportGenerator, ReportItem


logger = logging.getLogger(__name__)


def configure_logging() -> None:
    """Configure application logging."""
    logging.basicConfig(
        level=logging.INFO,
        format=(
            "%(asctime)s | %(levelname)s | "
            "%(name)s | %(message)s"
        ),
        datefmt="%Y-%m-%d %H:%M:%S",
    )


def build_report_items(result) -> list[ReportItem]:
    """Convert processing results into report items."""
    return [
        ReportItem(
            name=item.client.name,
            cpf=item.client.cpf,
            status=item.status,
            message=item.message,
            timestamp=item.timestamp.strftime(
                "%d/%m/%Y %H:%M:%S"
            ),
        )
        for item in result.results
    ]


def main() -> None:
    """Execute the complete RPA client registration workflow."""
    configure_logging()

    logger.info("Iniciando RPA Client Registration.")

    try:
        clients = read_clients()

        logger.info(
            "Clientes carregados da planilha: %d",
            len(clients),
        )

        processor = ClientBatchProcessor()
        result = processor.process(clients)

        report_items = build_report_items(result)

        report_path = ExcelReportGenerator().generate(
            report_items,
        )

        execution_duration = (
            result.finished_at - result.started_at
        )

        logger.info(
            "Relatório gerado com sucesso: %s",
            report_path,
        )

        logger.info(
            "Execução finalizada | Total: %d | "
            "Sucesso: %d | Erros: %d | Duração: %s",
            result.total,
            result.successful,
            result.failed,
            execution_duration,
        )

        print()
        print("=" * 60)
        print("RPA CLIENT REGISTRATION")
        print("=" * 60)
        print(f"Total processado : {result.total}")
        print(f"Sucesso          : {result.successful}")
        print(f"Erros            : {result.failed}")
        print(f"Relatório        : {report_path}")
        print(f"Duração          : {execution_duration}")
        print("=" * 60)

    except Exception:
        logger.exception(
            "Erro inesperado durante a execução do RPA."
        )
        raise


if __name__ == "__main__":
    main()