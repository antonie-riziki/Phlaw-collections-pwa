import re

from .errors import ShopError


def normalise_phone(raw):
    """Return a Kenyan mobile number as 2547XXXXXXXX / 2541XXXXXXXX."""
    digits = re.sub(r"\D", "", raw or "")
    if digits.startswith("0"):
        digits = "254" + digits[1:]
    elif len(digits) == 9:
        digits = "254" + digits
    if not re.fullmatch(r"254[17]\d{8}", digits):
        raise ShopError("Enter a Kenyan mobile number, for example 0712 345 678.", "invalid_phone")
    return digits
