"""Qatar IBAN syntax and MOD 97-10 checks. No bank or ownership lookup."""

from dataclasses import dataclass, field
import re

_SEPARATORS = str.maketrans('', '', ' \t\r\n\u00a0\u202f')


class InvalidIBAN(ValueError):
    """The text is not a structurally valid Qatar IBAN."""


@dataclass(frozen=True)
class QatarIBAN:
    compact: str = field(repr=False)

    @property
    def bank_code(self) -> str:
        return self.compact[4:8]

    @property
    def formatted(self) -> str:
        return ' '.join(self.compact[i:i + 4] for i in range(0, 29, 4))


def _mod97(chars: str) -> int:
    remainder = 0
    for ch in chars:
        if '0' <= ch <= '9':
            remainder = (remainder * 10 + ord(ch) - ord('0')) % 97
        else:
            remainder = (remainder * 100 + ord(ch) - ord('A') + 10) % 97
    return remainder


def validate(value: str) -> QatarIBAN:
    """Check structure and checksum, never account ownership or existence."""
    if not isinstance(value, str):
        raise InvalidIBAN('Expected text')
    text = value.translate(_SEPARATORS)
    if not text.isascii() or re.fullmatch(r'[A-Za-z0-9]*', text) is None:
        raise InvalidIBAN('Use Latin letters A-Z and digits 0-9')
    compact = text.upper()
    if len(compact) != 29:
        raise InvalidIBAN('A Qatar IBAN must contain 29 letters and digits')
    if not compact.startswith('QA'):
        raise InvalidIBAN('Expected Qatar country code QA')
    if not '02' <= compact[2:4] <= '98' or not compact[2:4].isdigit():
        raise InvalidIBAN('Expected check digits from 02 through 98')
    if re.fullmatch(r'[A-Z]{4}', compact[4:8]) is None:
        raise InvalidIBAN('The bank identifier must contain four letters')
    if _mod97(compact[4:] + compact[:4]) != 1:
        raise InvalidIBAN('Checksum does not match')
    return QatarIBAN(compact)


def is_valid(value: str) -> bool:
    try:
        validate(value)
    except InvalidIBAN:
        return False
    return True
