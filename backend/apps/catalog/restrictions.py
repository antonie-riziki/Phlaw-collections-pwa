"""Goods the business does not sell. Enforced on every product save."""
import re

from django.core.exceptions import ValidationError

RESTRICTED = {
    "alcohol and liquor": r"\b(alcohol(ic)?|liquor|whisk(e)?y|vodka|beer|gin|rum|brandy|tequila|champagne|"
                          r"wine(?![ -](glass|glasses|rack|opener)))\b",
    "phones": r"\b(smartphones?|mobile phones?|cell ?phones?|feature phones?|iphones?|sim cards?)\b",
    "electronics and appliances": r"\b(electric(al)?|electronics?|televisions?|tvs?|laptops?|computers?|tablets? pc|"
                                  r"headphones?|earphones?|earbuds|speakers?|radios?|cameras?|chargers?|power ?banks?|"
                                  r"blenders?|microwaves?|fridges?|refrigerators?|washing machines?|batter(y|ies)|usb|bluetooth)\b",
}


def check_restricted(*texts):
    haystack = " ".join(t for t in texts if t).lower()
    for label, pattern in RESTRICTED.items():
        match = re.search(pattern, haystack)
        if match:
            raise ValidationError(f"Phlaw Collections does not sell {label}. Remove “{match.group(0)}” to continue.")
