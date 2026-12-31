import io
import unittest
from unittest.mock import Mock

from pyTigerDriver import GSQL_Client


class QueryResponseTests(unittest.TestCase):
    def setUp(self):
        self.client = GSQL_Client()
        self.client._setup_connection = Mock()

    def query(self, lines):
        response = io.BytesIO(lines.encode('utf-8'))
        response.status = 200
        self.client._setup_connection.return_value.getresponse.return_value = response
        result = self.client.query('test query')
        self.assertTrue(response.closed)
        return result

    def test_error_details(self):
        lines = self.query('Syntax error\nline 2, column 5\n__GSQL__RETURN__CODE__,3\n')
        self.assertEqual(lines, ['Syntax error', 'line 2, column 5'])
        self.assertTrue(self.client.ExceptionDetected)
        self.assertEqual(self.client.ExceptionCode, 3)
        self.assertEqual(self.client.ExceptionText, 'Syntax error\nline 2, column 5')

    def test_success_clears_previous_error(self):
        self.query('Failed\n__GSQL__RETURN__CODE__,1\n')
        self.assertEqual(self.query('Done\n__GSQL__RETURN__CODE__,0\n'), ['Done'])
        self.assertFalse(self.client.ExceptionDetected)
        self.assertEqual(self.client.ExceptionCode, '')
        self.assertEqual(self.client.ExceptionText, '')

    def test_code_without_message(self):
        self.assertEqual(self.query('__GSQL__RETURN__CODE__,2\n'), [])
        self.assertEqual(self.client.ExceptionCode, 2)
        self.assertEqual(self.client.ExceptionText, '')
