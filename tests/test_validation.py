"""Unit tests for client validation."""

from src.validation import (
    validate_cpf,
    validate_email,
)


def test_validate_cpf_accepts_valid_cpf() -> None:
    """Valid CPF should be accepted."""
    result = validate_cpf("529.982.247-25")

    assert result.is_valid is True
    assert result.message == ""


def test_validate_cpf_rejects_invalid_cpf() -> None:
    """Invalid CPF should be rejected."""
    result = validate_cpf("529.982.247-26")

    assert result.is_valid is False
    assert result.message == "CPF inválido."


def test_validate_cpf_rejects_repeated_digits() -> None:
    """CPF containing repeated digits should be rejected."""
    result = validate_cpf("111.111.111-11")

    assert result.is_valid is False


def test_validate_email_accepts_valid_email() -> None:
    """Valid email should be accepted."""
    result = validate_email("cliente@email.com")

    assert result.is_valid is True


def test_validate_email_rejects_invalid_email() -> None:
    """Invalid email should be rejected."""
    result = validate_email("email-invalido")

    assert result.is_valid is False