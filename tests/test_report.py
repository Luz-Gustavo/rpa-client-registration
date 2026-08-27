from pathlib import Path

from openpyxl import load_workbook

from src.report import (
    ExcelReportGenerator,
    ReportItem,
    ReportSummary,
)


def create_report_items() -> list[ReportItem]:
    """Create sample report items for testing."""
    return [
        ReportItem(
            name="João Silva",
            cpf="529.982.247-25",
            status="success",
            message="Cliente cadastrado com sucesso.",
            timestamp="27/08/2026 13:00:00",
        ),
        ReportItem(
            name="Carlos Oliveira",
            cpf="529.982.247-26",
            status="error",
            message="CPF inválido.",
            timestamp="27/08/2026 13:00:01",
        ),
    ]


def test_report_summary() -> None:
    """Calculate execution statistics correctly."""
    items = create_report_items()

    summary = ReportSummary(
        total=len(items),
        successful=1,
        failed=1,
        execution_time="27/08/2026 13:00:00",
    )

    assert summary.total == 2
    assert summary.successful == 1
    assert summary.failed == 1
    assert summary.success_rate == 50.0


def test_report_summary_empty_execution() -> None:
    """Empty executions should have a zero success rate."""
    summary = ReportSummary(
        total=0,
        successful=0,
        failed=0,
        execution_time="27/08/2026 13:00:00",
    )

    assert summary.success_rate == 0.0


def test_generate_excel_report(tmp_path: Path) -> None:
    """Generate an Excel report with summary and details."""
    items = create_report_items()

    output_path = tmp_path / "execution_test.xlsx"

    generator = ExcelReportGenerator(
        output_directory=tmp_path,
    )

    generated_path = generator.generate(
        items,
        output_path=output_path,
    )

    assert generated_path == output_path
    assert generated_path.exists()

    workbook = load_workbook(generated_path)

    assert "Resumo" in workbook.sheetnames
    assert "Detalhes" in workbook.sheetnames


def test_report_summary_content(tmp_path: Path) -> None:
    """Verify the summary worksheet contents."""
    items = create_report_items()

    output_path = tmp_path / "execution_test.xlsx"

    generator = ExcelReportGenerator(
        output_directory=tmp_path,
    )

    generator.generate(
        items,
        output_path=output_path,
    )

    workbook = load_workbook(output_path)
    worksheet = workbook["Resumo"]

    assert worksheet["A1"].value == "Indicador"
    assert worksheet["B1"].value == "Valor"

    assert worksheet["A2"].value == "Total processado"
    assert worksheet["B2"].value == 2

    assert worksheet["A3"].value == "Clientes cadastrados"
    assert worksheet["B3"].value == 1

    assert worksheet["A4"].value == "Clientes com erro"
    assert worksheet["B4"].value == 1

    assert worksheet["A5"].value == "Taxa de sucesso"
    assert worksheet["B5"].value == "50.00%"


def test_report_details_content(tmp_path: Path) -> None:
    """Verify the details worksheet contents."""
    items = create_report_items()

    output_path = tmp_path / "execution_test.xlsx"

    generator = ExcelReportGenerator(
        output_directory=tmp_path,
    )

    generator.generate(
        items,
        output_path=output_path,
    )

    workbook = load_workbook(output_path)
    worksheet = workbook["Detalhes"]

    assert worksheet["A1"].value == "Cliente"
    assert worksheet["B1"].value == "CPF"
    assert worksheet["C1"].value == "Status"
    assert worksheet["D1"].value == "Mensagem"
    assert worksheet["E1"].value == "Horário"

    assert worksheet["A2"].value == "João Silva"
    assert worksheet["C2"].value == "success"

    assert worksheet["A3"].value == "Carlos Oliveira"
    assert worksheet["C3"].value == "error"
    assert worksheet["D3"].value == "CPF inválido."