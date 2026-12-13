"""Offline command-line checks with redacted reports by default."""

import argparse
import csv
import sys

from . import InvalidIBAN, __version__, validate


def _single(*, format_value: bool) -> int:
    # Read at most one reasonably sized input. No account numbers in argv.
    if sys.stdin.isatty():
        print('Enter a Qatar IBAN, then press Enter.', file=sys.stderr)
    line = sys.stdin.readline(4097)
    if len(line) > 4096:
        print('Input line is too long', file=sys.stderr)
        return 2
    try:
        parsed = validate(line)
    except InvalidIBAN as exc:
        print(f'Invalid: {exc}', file=sys.stderr)
        return 1
    print(parsed.formatted if format_value else 'Format and checksum pass')
    return 0


def _csv_report(path: str, column: str) -> int:
    try:
        with open(path, newline='', encoding='utf-8-sig') as source:
            reader = csv.reader(source, strict=True)
            header = next(reader, [])
            if header.count(column) != 1:
                print('Expected exactly one matching column in the CSV header', file=sys.stderr)
                return 2
            col = header.index(column)
            writer = csv.writer(sys.stdout, lineterminator='\n')
            writer.writerow(('record', 'status', 'detail'))
            failures = False
            for record, row in enumerate(reader, start=2):
                if len(row) != len(header):
                    failures = True
                    writer.writerow((record, 'invalid', 'Row width differs from header'))
                    continue
                try:
                    validate(row[col])
                except InvalidIBAN as exc:
                    failures = True
                    writer.writerow((record, 'invalid', str(exc)))
                else:
                    writer.writerow((record, 'pass', 'Format and checksum pass'))
    except (OSError, UnicodeError, csv.Error):
        print('Unable to read CSV or write report. Treat any report as incomplete.', file=sys.stderr)
        return 2
    return int(failures)


def main(argv=None) -> int:
    parser = argparse.ArgumentParser(prog='qa-iban', description='Check Qatar IBAN syntax and checksum offline.')
    parser.add_argument('--version', action='version', version=f'%(prog)s {__version__}')
    commands = parser.add_subparsers(dest='command', required=True)
    commands.add_parser('check', help='check one line from standard input, without printing it')
    commands.add_parser('format', help='check and print one groups-of-four IBAN from standard input')
    batch = commands.add_parser('csv', help='check one column of a local UTF-8 comma-separated file')
    batch.add_argument('path')
    batch.add_argument('--column', default='iban', help='exact column header (default: iban)')
    args = parser.parse_args(argv)
    if args.command == 'csv':
        return _csv_report(args.path, args.column)
    return _single(format_value=args.command == 'format')
