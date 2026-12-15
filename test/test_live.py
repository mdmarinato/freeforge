import io
import unittest
from contextlib import redirect_stderr, redirect_stdout
from subprocess import CompletedProcess
from unittest.mock import patch

from scripts import check_live


class PublicChecks(unittest.TestCase):
    def check(self, *bodies):
        responses = [CompletedProcess([], 0, stdout=body) for body in bodies]
        with patch.object(check_live.subprocess, "run", side_effect=responses) as run:
            with redirect_stdout(io.StringIO()), redirect_stderr(io.StringIO()):
                code = check_live.main()
            self.assertEqual(run.call_count, 3)
            return code

    def test_status_and_body_are_required_for_each_endpoint(self):
        guide = b"<title>Publish your site with freeforge</title>\n200"
        ok = b"freeforge-ok\n200"
        self.assertEqual(self.check(guide, ok, ok), 0)
        self.assertEqual(self.check(b"maintenance\n200", ok, ok), 1)
        self.assertEqual(self.check(guide, b"freeforge-ok\n502", ok), 1)
        self.assertEqual(self.check(guide, ok, b"unexpected\n200"), 1)
