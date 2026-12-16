import io
import tempfile
import unittest
from contextlib import redirect_stderr, redirect_stdout
from pathlib import Path

import csvslice

SAMPLE = (
    'id,name,status,team\n'
    '1,Ada,active,core\n'
    '2,Grace,active,core\n'
    '3,Linus,paused,infra\n'
)


class ParseWhereTests(unittest.TestCase):
    def test_parses_repeated_predicates(self):
        parsed = csvslice.parse_where(['status=active', 'team=core'])
        self.assertEqual(parsed, [('status', 'active'), ('team', 'core')])

    def test_rejects_missing_equals(self):
        with self.assertRaises(csvslice.SliceError):
            csvslice.parse_where(['status'])

    def test_rejects_empty_key(self):
        with self.assertRaises(csvslice.SliceError):
            csvslice.parse_where(['=active'])

    def test_strips_surrounding_space(self):
        self.assertEqual(csvslice.parse_where([' status = active ']), [('status', 'active')])


class ColumnTests(unittest.TestCase):
    def test_parse_columns_deduplicates(self):
        self.assertEqual(csvslice.parse_columns('id, name,id'), ['id', 'name'])

    def test_parse_columns_rejects_blank(self):
        with self.assertRaises(csvslice.SliceError):
            csvslice.parse_columns(' , ')

    def test_resolve_columns_reports_missing(self):
        with self.assertRaises(csvslice.SliceError) as caught:
            csvslice.resolve_columns(['id', 'name'], ['id', 'team'])
        self.assertIn('team', str(caught.exception))


class PredicateTests(unittest.TestCase):
    def test_row_matches_requires_all_predicates(self):
        row = {'id': '1', 'status': 'active', 'team': 'core'}
        self.assertTrue(csvslice.row_matches(row, [('status', 'active'), ('team', 'core')]))
        self.assertFalse(csvslice.row_matches(row, [('status', 'active'), ('team', 'infra')]))

    def test_validate_predicates_reports_unknown_column(self):
        with self.assertRaises(csvslice.SliceError):
            csvslice.validate_predicates(['id', 'name'], [('status', 'active')])


class CliTests(unittest.TestCase):
    def write_sample(self, directory: str) -> Path:
        path = Path(directory) / 'data.csv'
        path.write_text(SAMPLE, encoding='utf-8')
        return path

    def test_filters_and_projects(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_sample(directory)
            out = io.StringIO()
            with redirect_stdout(out):
                code = csvslice.main([str(path), '--where', 'status=active', '--columns', 'id,name'])
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), 'id,name\n1,Ada\n2,Grace\n')

    def test_writes_header_when_no_rows_match(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_sample(directory)
            out = io.StringIO()
            with redirect_stdout(out):
                code = csvslice.main([str(path), '--where', 'status=missing'])
            self.assertEqual(code, 0)
            self.assertEqual(out.getvalue(), 'id,name,status,team\n')

    def test_unknown_column_exits_two(self):
        with tempfile.TemporaryDirectory() as directory:
            path = self.write_sample(directory)
            err = io.StringIO()
            with redirect_stderr(err):
                code = csvslice.main([str(path), '--columns', 'id,owner'])
            self.assertEqual(code, 2)
            self.assertIn('owner', err.getvalue())

    def test_missing_file_exits_two(self):
        err = io.StringIO()
        with redirect_stderr(err):
            code = csvslice.main(['no-such-file.csv'])
        self.assertEqual(code, 2)
        self.assertIn('csvslice:', err.getvalue())


if __name__ == '__main__':
    unittest.main()
