import uuid


def validate_amount(amount) -> bool:
    """Returns True if amount is a positive integer (pence/cents), False otherwise."""
    if amount is None:
        return False
    if isinstance(amount, bool):
        return False
    if not isinstance(amount, int):
        return False
    return amount >= 1


def validate_currency(currency) -> bool:
    """Returns True if currency is a non-empty 3-character string."""
    if not isinstance(currency, str):
        return False
    return len(currency) == 3


def validate_email(email) -> bool:
    """Returns True if email contains '@' and '.'."""
    if not isinstance(email, str):
        return False
    return "@" in email and "." in email


def generate_id(prefix: str) -> str:
    """Returns a prefixed unique string e.g. generate_id('pay') -> 'pay_abc123'."""
    unique = uuid.uuid4().hex[:8]
    return f"{prefix}_{unique}"
