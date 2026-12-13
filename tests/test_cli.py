import csv
import io
from pathlib import Path
import subprocess
import sys
import tempfile
import unittest

EXAMPLE = 'QA70ZZZZ0123456789ABCDEFGHIJK'


def run(*args, data=''):
    return subprocess.run([sys.executable, '-m', 'qa_iban', *args], input=data,
                          capture_output=True, text=True, timeout=15)


class CliTests(unittest.TestCase):
    def test_version_and_help(self):
        self.assertEqual(run('--version').stdout.strip(), 'qa-iban 0.1.0')
        self.assertIn('checksum offline', run('--help').stdout)

    def test_single_success_redacts_input(self):
        result = run('check', data=EXAMPLE + '\n')
        self.assertEqual((result.returncode, result.stdout, result.stderr),
                         (0, 'Format and checksum pass\n', ''))

    def test_single_bad_input(self):
        result = run('check', data='PRIVATE_INVALID_INPUT')
        self.assertEqual(result.returncode, 1)
        self.assertNotIn('PRIVATE', result.stdout + result.stderr)
        self.assertEqual(run('check', data='A' * 5000).returncode, 2)

    def test_format_is_explicit(self):
        result = run('format', data=EXAMPLE.lower())
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout.strip(), 'QA70 ZZZZ 0123 4567 89AB CDEF GHIJ K')
        result = run('format', data='invalid')
        self.assertEqual((result.returncode, result.stdout), (1, ''))

    def csv_result(self, content, *args):
        with tempfile.TemporaryDirectory() as temp:
            source = Path(temp) / 'input.csv'
            source.write_bytes(content)
            result = run('csv', str(source), *args)
            self.assertEqual(source.read_bytes(), content)
            return result

    def test_csv_bom_multiline_wrong_width_and_no_private_cells(self):
        source = f'\ufeffName,IBAN\r\n"Do not\r\ncopy this",{EXAMPLE}\r\n=CELL(),BAD\r\nAlice\r\n'
        result = self.csv_result(source.encode(), '--column', 'IBAN')
        self.assertEqual(result.returncode, 1)
        self.assertEqual(list(csv.reader(io.StringIO(result.stdout))), [
            ['record', 'status', 'detail'], ['2', 'pass', 'Format and checksum pass'],
            ['3', 'invalid', 'A Qatar IBAN must contain 29 letters and digits'],
            ['4', 'invalid', 'Row width differs from header']])

    def test_csv_rejects_missing_and_duplicate_header(self):
        for source in (b'', b'other\n', b'iban,iban\n'):
            with self.subTest(source=source):
                result = self.csv_result(source)
                self.assertEqual((result.returncode, result.stdout), (2, ''))

    def test_csv_header_only_and_success(self):
        self.assertEqual(self.csv_result(b'iban\n').stdout, 'record,status,detail\n')
        self.assertEqual(self.csv_result(f'iban\n{EXAMPLE}\n'.encode()).returncode, 0)

    def test_csv_invalid_bytes_quotes_and_unavailable_file(self):
        self.assertEqual(run('csv', 'nonexistent-qa-iban-test.csv').returncode, 2)
        for source in (b'iban\n\xff\n', b'iban\n"not-closed\n'):
            with self.subTest(source=source):
                result = self.csv_result(source)
                self.assertEqual(result.returncode, 2)
                self.assertIn('incomplete', result.stderr)
