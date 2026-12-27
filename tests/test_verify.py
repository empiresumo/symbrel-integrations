import contextlib
import io
import json
import unittest
from unittest.mock import patch
from test_runtime import client, snapshot, task
from symbrel_integrations.verify import verify, main

class VerifyTests(unittest.TestCase):
    def test_scoped_read_and_gate(self):
        self.assertEqual(verify('runtime', client(snapshot(), task()), 'T-1'), (3, len(snapshot()['objects'])))

    def test_drift_fails(self):
        from symbrel_integrations import TaskNotCurrent
        with self.assertRaises(TaskNotCurrent):
            verify('runtime', client(snapshot(), task(status='needs_review')), 'T-1')

    def test_exception_is_redacted(self):
        output = io.StringIO()
        with patch('symbrel_integrations.verify.Runtime.from_env', side_effect=ValueError('private token or decision')), contextlib.redirect_stdout(output):
            self.assertEqual(main(['runtime', '--task-id', 'T-1']), 1)
        self.assertFalse(json.loads(output.getvalue())['success'])
        self.assertNotIn('private token or decision', output.getvalue())
