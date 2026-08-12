"""
Client data validation module.

Contains business rules used to validate customer records
before they are submitted to the web application.
"""

from __future__ import annotations

import re
from dataclasses import dataclass

from src.utils import normalize_text, only_digits


# ---------------------------------------------------------------------------
# Validation constants
# ---------------------------------------------------------------------------

MIN_NAME_LENGTH = 3

MIN_PHONE_DIGITS = 10
MAX_PHONE_DIGITS = 11


# ---------------------------------------------------------------------------
# Validation result
# ---------------------------------------------------------------------------


@dataclass(frozen=True)
class ValidationResult:
    """
    Represents the result of a validation operation.

    Attributes:
        is_valid: Indicates whether the value passed validation.
        message: Describes the validation result.
    """

    is_valid: bool
    message: str = ""


# ---------------------------------------------------------------------------
# Individual validators
# ---------------------------------------------------------------------------


def validate_name(name: object) -> ValidationResult:
    """
    Validate a customer's name.

    A valid name must:
    - exist;
    - contain at least three characters;
    - not consist exclusively of numbers.

    Args:
        name: Customer name.

    Returns:
        ValidationResult containing the validation status.
    """
    normalized_name = normalize_text(name)

    if not normalized_name:
        return ValidationResult(
            is_valid=False,
            message="Nome é obrigatório.",
        )

    if len(normalized_name) < MIN_NAME_LENGTH:
        return ValidationResult(
            is_valid=False,
            message=(
                f"Nome deve possuir pelo menos "
                f"{MIN_NAME_LENGTH} caracteres."
            ),
        )

    if normalized_name.isdigit():
        return ValidationResult(
            is_valid=False,
            message="Nome não pode conter somente números.",
        )

    return ValidationResult(is_valid=True)


def validate_cpf(cpf: object) -> ValidationResult:
    """
    Validate a Brazilian CPF using its verification digits.

    The validator accepts both formatted and unformatted CPF values.

    Args:
        cpf: CPF value.

    Returns:
        ValidationResult containing the validation status.
    """
    digits = only_digits(cpf)

    if not digits:
        return ValidationResult(
            is_valid=False,
            message="CPF é obrigatório.",
        )

    if len(digits) != 11:
        return ValidationResult(
            is_valid=False,
            message="CPF deve possuir 11 dígitos.",
        )

    if len(set(digits)) == 1:
        return ValidationResult(
            is_valid=False,
            message="CPF inválido.",
        )

    first_digit = _calculate_cpf_digit(
        digits[:9],
    )

    if first_digit != int(digits[9]):
        return ValidationResult(
            is_valid=False,
            message="CPF inválido.",
        )

    second_digit = _calculate_cpf_digit(
        digits[:10],
    )

    if second_digit != int(digits[10]):
        return ValidationResult(
            is_valid=False,
            message="CPF inválido.",
        )

    return ValidationResult(is_valid=True)


def validate_email(email: object) -> ValidationResult:
    """
    Validate an email address.

    Args:
        email: Email value.

    Returns:
        ValidationResult containing the validation status.
    """
    normalized_email = normalize_text(email)

    if not normalized_email:
        return ValidationResult(
            is_valid=False,
            message="E-mail é obrigatório.",
        )

    pattern = (
        r"^[A-Za-z0-9.!#$%&'*+/=?^_`{|}~-]+"
        r"@"
        r"[A-Za-z0-9]"
        r"(?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?"
        r"(?:\.[A-Za-z0-9]"
        r"(?:[A-Za-z0-9-]{0,61}[A-Za-z0-9])?)+$"
    )

    if not re.fullmatch(pattern, normalized_email):
        return ValidationResult(
            is_valid=False,
            message="E-mail inválido.",
        )

    return ValidationResult(is_valid=True)


def validate_phone(phone: object) -> ValidationResult:
    """
    Validate a Brazilian phone number.

    The validator accepts formatted and unformatted numbers.

    Valid lengths:
        - 10 digits for landline numbers;
        - 11 digits for mobile numbers.

    Args:
        phone: Phone number.

    Returns:
        ValidationResult containing the validation status.
    """
    digits = only_digits(phone)

    if not digits:
        return ValidationResult(
            is_valid=False,
            message="Telefone é obrigatório.",
        )

    if not (
        MIN_PHONE_DIGITS
        <= len(digits)
        <= MAX_PHONE_DIGITS
    ):
        return ValidationResult(
            is_valid=False,
            message=(
                "Telefone deve possuir "
                "10 ou 11 dígitos."
            ),
        )

    return ValidationResult(is_valid=True)


def validate_required_field(
    value: object,
    field_name: str,
) -> ValidationResult:
    """
    Validate a generic required field.

    Args:
        value: Field value.
        field_name: Human-readable field name.

    Returns:
        ValidationResult containing the validation status.
    """
    if not normalize_text(value):
        return ValidationResult(
            is_valid=False,
            message=f"{field_name} é obrigatório.",
        )

    return ValidationResult(is_valid=True)


# ---------------------------------------------------------------------------
# Complete client validation
# ---------------------------------------------------------------------------


def validate_client(
    name: object,
    cpf: object,
    email: object,
    phone: object,
    city: object,
    state: object,
) -> list[str]:
    """
    Validate all customer fields.

    All validation errors are collected instead of stopping
    at the first invalid field.

    Args:
        name: Customer name.
        cpf: Customer CPF.
        email: Customer email.
        phone: Customer phone.
        city: Customer city.
        state: Customer state.

    Returns:
        List containing validation error messages.

        An empty list indicates that the customer is valid.
    """
    errors: list[str] = []

    validations = (
        validate_name(name),
        validate_cpf(cpf),
        validate_email(email),
        validate_phone(phone),
        validate_required_field(
            city,
            "Cidade",
        ),
        validate_required_field(
            state,
            "Estado",
        ),
    )

    for result in validations:
        if not result.is_valid:
            errors.append(result.message)

    return errors


# ---------------------------------------------------------------------------
# Internal CPF calculation
# ---------------------------------------------------------------------------


def _calculate_cpf_digit(base_digits: str) -> int:
    """
    Calculate one CPF verification digit.

    Args:
        base_digits: CPF digits used as the calculation base.

    Returns:
        Calculated verification digit.
    """
    weight = len(base_digits) + 1

    total = sum(
        int(digit) * (weight - index)
        for index, digit in enumerate(base_digits)
    )

    remainder = total % 11

    if remainder < 2:
        return 0

    return 11 - remainder