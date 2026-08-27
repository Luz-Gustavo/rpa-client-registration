from dataclasses import dataclass
from datetime import datetime
from pathlib import Path

from openpyxl import Workbook
from openpyxl.styles import Font
from openpyxl.utils import get_column_letter


@dataclass(frozen=True)
class ReportItem:
    """Represent a single client result in the execution report."""

    name: str
    cpf: str
    status: str
    message: str
    timestamp: str


@dataclass(frozen=True)
class ReportSummary:
    """Represent summary information about an execution."""

    total: int
    successful: int
    failed: int
    execution_time: str

    @property
    def success_rate(self) -> float:
        """Return the execution success rate as a percentage."""
        if self.total == 0:
            return 0.0

        return (self.successful / self.total) * 100


class ExcelReportGenerator:
    """Generate Excel reports for RPA executions."""

    def __init__(self, output_directory: str | Path = "reports") -> None:
        """Initialize the report generator."""
        self.output_directory = Path(output_directory)

    def generate(
        self,
        items: list[ReportItem],
        output_path: str | Path | None = None,
    ) -> Path:
        """Generate an Excel report and return its file path."""
        self.output_directory.mkdir(parents=True, exist_ok=True)

        summary = self._build_summary(items)

        if output_path is None:
            output_path = self._build_default_path()

        output_path = Path(output_path)

        workbook = Workbook()

        summary_sheet = workbook.active
        summary_sheet.title = "Resumo"

        details_sheet = workbook.create_sheet("Detalhes")

        self._write_summary(summary_sheet, summary)
        self._write_details(details_sheet, items)

        workbook.save(output_path)

        return output_path

    def _build_summary(
        self,
        items: list[ReportItem],
    ) -> ReportSummary:
        """Build execution summary from report items."""
        successful = sum(
            1 for item in items if item.status == "success"
        )

        failed = sum(
            1 for item in items if item.status == "error"
        )

        return ReportSummary(
            total=len(items),
            successful=successful,
            failed=failed,
            execution_time=datetime.now().strftime(
                "%d/%m/%Y %H:%M:%S"
            ),
        )

    def _build_default_path(self) -> Path:
        """Build the default report file path."""
        timestamp = datetime.now().strftime("%Y%m%d_%H%M%S")

        return self.output_directory / (
            f"execution_{timestamp}.xlsx"
        )

    def _write_summary(
        self,
        worksheet,
        summary: ReportSummary,
    ) -> None:
        """Write execution summary to the worksheet."""
        rows = [
            ("Indicador", "Valor"),
            ("Total processado", summary.total),
            ("Clientes cadastrados", summary.successful),
            ("Clientes com erro", summary.failed),
            ("Taxa de sucesso", f"{summary.success_rate:.2f}%"),
            ("Horário da execução", summary.execution_time),
        ]

        for row in rows:
            worksheet.append(row)

        self._format_header(worksheet)
        self._adjust_column_widths(worksheet)

    def _write_details(
        self,
        worksheet,
        items: list[ReportItem],
    ) -> None:
        """Write individual client results to the worksheet."""
        headers = [
            "Cliente",
            "CPF",
            "Status",
            "Mensagem",
            "Horário",
        ]

        worksheet.append(headers)

        for item in items:
            worksheet.append(
                [
                    item.name,
                    item.cpf,
                    item.status,
                    item.message,
                    item.timestamp,
                ]
            )

        self._format_header(worksheet)
        self._adjust_column_widths(worksheet)

    @staticmethod
    def _format_header(worksheet) -> None:
        """Apply formatting to the worksheet header."""
        for cell in worksheet[1]:
            cell.font = Font(bold=True)

    @staticmethod
    def _adjust_column_widths(worksheet) -> None:
        """Adjust worksheet columns according to their content."""
        for column_cells in worksheet.columns:
            max_length = 0
            column_letter = get_column_letter(
                column_cells[0].column
            )

            for cell in column_cells:
                value = str(cell.value or "")
                max_length = max(max_length, len(value))

            worksheet.column_dimensions[column_letter].width = (
                min(max_length + 2, 60)
            )