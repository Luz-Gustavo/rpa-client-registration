"""
Command-line interface for RPA Client Registration.
"""

from __future__ import annotations

import logging
from typing import Optional

import typer

from src.excel import read_clients
from src.processor import ClientBatchProcessor
from src.report import ExcelReportGenerator, ReportItem


app = typer.Typer(
    name="rpa-client-registration",
    help="Automação de cadastro de clientes via Selenium.",
    add_completion=False,
)

logger = logging.getLogger(__name__)

VERSION = "1.0.0"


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


def execute_process() -> None:
    """Execute the complete RPA workflow."""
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

        typer.echo()
        typer.echo("=" * 60)
        typer.echo("RPA CLIENT REGISTRATION")
        typer.echo("=" * 60)
        typer.echo(f"Total processado : {result.total}")
        typer.echo(f"Sucesso          : {result.successful}")
        typer.echo(f"Erros            : {result.failed}")
        typer.echo(f"Relatório        : {report_path}")
        typer.echo(f"Duração          : {execution_duration}")
        typer.echo("=" * 60)

    except Exception:
        logger.exception(
            "Erro inesperado durante a execução do RPA."
        )
        raise typer.Exit(code=1)


@app.command()
def run() -> None:
    """Execute the complete client registration workflow."""
    execute_process()


@app.command()
def validate() -> None:
    """Validate the input spreadsheet without opening the browser."""
    configure_logging()

    logger.info("Iniciando validação da planilha.")

    try:
        clients = read_clients()

        from src.validation import validate_client

        errors = 0

        for client in clients:
            validation_errors = validate_client(
                client.name,
                client.cpf,
                client.email,
                client.phone,
                client.city,
                client.state,
            )

            if validation_errors:
                errors += 1

                typer.echo(
                    f"[ERRO] {client.name}: "
                    f"{'; '.join(validation_errors)}"
                )
            else:
                typer.echo(
                    f"[OK] {client.name}"
                )

        typer.echo()
        typer.echo(f"Total de clientes: {len(clients)}")
        typer.echo(f"Clientes com erro: {errors}")
        typer.echo(
            f"Clientes válidos: {len(clients) - errors}"
        )

        if errors:
            raise typer.Exit(code=1)

    except typer.Exit:
        raise

    except Exception:
        logger.exception(
            "Erro inesperado durante a validação."
        )
        raise typer.Exit(code=1)


@app.command()
def version() -> None:
    """Display the application version."""
    typer.echo(
        f"RPA Client Registration v{VERSION}"
    )


def main() -> None:
    """Start the command-line application."""
    app()


if __name__ == "__main__":
    main()