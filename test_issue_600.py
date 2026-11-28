# -*- coding: utf-8 -*-
"""Issue #600: /stream/{n} returns an additional newline.

A streaming JSON client expects the n JSON objects to be separated by newlines,
with no extra newline after the last one (for any n, including n > 1).
"""
import json
import unittest

import httpbin


class StreamNoTrailingNewlineTestCase(unittest.TestCase):

    def setUp(self):
        self.app = httpbin.app.test_client()

    def stream_body(self, n):
        response = self.app.get('/stream/{0}'.format(n))
        self.assertEqual(response.status_code, 200)
        return response.get_data(as_text=True)

    def test_stream_has_no_trailing_newline(self):
        endings = {n: repr(self.stream_body(n)[-1:]) for n in (1, 2, 3, 10)}
        with_newline = [n for n, last in endings.items() if last == repr('\n')]
        self.assertEqual(with_newline, [],
                         '/stream/n ends with an extra newline for n in %s' % with_newline)

    def test_stream_objects_are_separated_by_single_newlines(self):
        for n in (1, 2, 5):
            lines = self.stream_body(n).split('\n')
            self.assertEqual(len(lines), n,
                             '/stream/%d: expected %d lines, got %d' % (n, n, len(lines)))
            ids = [json.loads(line)['id'] for line in lines]
            self.assertEqual(ids, list(range(n)))


if __name__ == '__main__':
    unittest.main()
