import random
import string
import unittest

from qa_iban import InvalidIBAN, is_valid, validate

EXAMPLE = 'QA70ZZZZ0123456789ABCDEFGHIJK'


class IbanTests(unittest.TestCase):
    def test_qcb_published_checksum_example(self):
        self.assertTrue(is_valid('QA64SCBL000000000001375025601'))

    def test_swift_registry_example(self):
        self.assertTrue(is_valid("QA58DOHB00001234567890ABCDEFG"))

    def test_parse_and_format_example(self):
        iban = validate(EXAMPLE)
        self.assertEqual(iban.compact, EXAMPLE)
        self.assertEqual(iban.bank_code, 'ZZZZ')
        self.assertEqual(iban.formatted, 'QA70 ZZZZ 0123 4567 89AB CDEF GHIJ K')
        self.assertNotIn(EXAMPLE, repr(iban))

    def test_copied_print_formats(self):
        for sep in (' ', '\t', '\n', '\u00a0', '\u202f'):
            with self.subTest(separator=repr(sep)):
                text = sep.join(validate(EXAMPLE).formatted.lower().split())
                self.assertEqual(validate(text).compact, EXAMPLE)

    def test_no_confusables_or_raw_values_in_errors(self):
        for text in (EXAMPLE.replace('7', '٧'), EXAMPLE.replace('K', 'K'),
                     EXAMPLE.replace('ZZ', 'ＺＺ'), EXAMPLE + '\u200b', EXAMPLE + '-',
                     'QA00\x1b[33mSECRET'):
            with self.subTest(text=text):
                with self.assertRaises(InvalidIBAN) as error:
                    validate(text)
                self.assertNotIn('SECRET', str(error.exception))
                self.assertNotIn('\x1b', str(error.exception))

    def test_bad_shapes(self):
        for text in (None, 57, '', EXAMPLE[1:], EXAMPLE + 'A',
                     'GB' + EXAMPLE[2:], EXAMPLE[:4] + '7' + EXAMPLE[5:],
                     'QAAB' + EXAMPLE[4:], EXAMPLE[:-1] + 'L'):
            with self.subTest(text=text):
                self.assertFalse(is_valid(text))

    def test_noncanonical_check_digit_aliases(self):
        # Each invalid alias differs from its canonical digit pair by 97.
        aliases = {'02': '99', '97': '00', '98': '01'}
        observed = set()
        for i in range(97):
            bban = f'ZZZZ{i:021d}'
            check = reference_digits(bban)
            if check in aliases:
                observed.add(check)
                self.assertTrue(is_valid(f'QA{check}{bban}'))
                self.assertFalse(is_valid(f'QA{aliases[check]}{bban}'))
        self.assertEqual(observed, set(aliases))

    def test_randomized_against_independent_integer_calculation(self):
        rng = random.Random(111)
        for _ in range(250):
            bban = 'ZZZZ' + ''.join(rng.choices(string.ascii_uppercase + string.digits, k=21))
            digits = reference_digits(bban)
            self.assertTrue(is_valid(f'QA{digits}{bban}'))
            wrong = str((int(digits) + 1) % 100).zfill(2)
            self.assertFalse(is_valid(f'QA{wrong}{bban}'))


def reference_digits(bban):
    mapping = dict(zip(string.ascii_uppercase, map(str, range(10, 36))))
    decimal = int(''.join(mapping.get(ch, ch) for ch in bban + 'QA00'))
    return str(98 - decimal % 97).zfill(2)
