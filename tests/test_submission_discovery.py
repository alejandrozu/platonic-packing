"""Archive-only form and transient transport regressions, without geometry fixtures."""
import io
import json
from pathlib import Path
import sys
import unittest
from unittest.mock import Mock, call, patch
from urllib.error import HTTPError, URLError
import zipfile

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / 'scripts'))
import submission_batch

URL = 'https://github.com/user-attachments/files/12345/native-witnesses.zip'
RECORD = {'piece': 'tetrahedron', 'container': 'cube', 'n': 1, 's_full': 2,
          'pieces': [[0, 0, 0, 1, 0, 0, 0]]}


def witness_archive():
    data = io.BytesIO()
    with zipfile.ZipFile(data, 'w') as archive:
        archive.writestr('records/example.json', json.dumps(RECORD))
    return data.getvalue()


def response(data=b'example ZIP bytes', *, headers=None, url=URL, error=None):
    result = Mock()
    result.__enter__ = Mock(return_value=result)
    result.__exit__ = Mock(return_value=False)
    result.url, result.headers = url, headers or {}
    result.read = Mock(return_value=data, side_effect=error)
    return result


class ArchiveOnlyForms(unittest.TestCase):
    def test_empty_form_fence_does_not_create_a_rejected_candidate(self):
        payload = witness_archive()
        for text in ('```json\n\n```', '```json\n  \n\t\n```', '```\n\n```',
                     '```json\n```', '```json\r\n\r\n```', '  ```json\n  \n  ```'):
            with self.subTest(text=text):
                rows, attachments, _ = submission_batch.discover(
                    '### Batch archives\n' + URL, {'packing': text}, downloader=lambda _: payload)
                self.assertEqual(len(rows), 1)
                self.assertEqual(rows[0]['object'], RECORD)
                self.assertEqual(attachments[0]['native_candidates'], 1)
                self.assertNotIn('error', rows[0])

    def test_empty_fence_without_a_witness_still_fails(self):
        with self.assertRaisesRegex(submission_batch.BatchError, 'empty'):
            submission_batch.discover('', {'packing': '```json\n\n```'})

    def test_invalid_nonempty_inline_json_is_still_reported_alongside_the_archive(self):
        rows, _, _ = submission_batch.discover(
            URL, {'packing': '```json\ninvalid\n```'}, downloader=lambda _: witness_archive())
        self.assertEqual(len(rows), 2)
        self.assertIn('Packing JSON is invalid', rows[0]['error'])
        self.assertEqual(rows[1]['object'], RECORD)

    def test_blank_fence_does_not_hide_a_valid_second_inline_witness(self):
        rows, _, _ = submission_batch.discover('', {
            'packing': '```json\n\n```\n```json\n' + json.dumps(RECORD) + '\n```'})
        self.assertEqual([row['object'] for row in rows], [RECORD])


class AttachmentDownloads(unittest.TestCase):
    def download(self, responses):
        opener = Mock()
        opener.open.side_effect = responses
        with patch.object(submission_batch, 'build_opener', return_value=opener), \
                patch.object(submission_batch.time, 'sleep') as sleep:
            data = submission_batch.download_archive(URL)
        return data, opener, sleep

    def test_connect_timeout_retries_and_recovers(self):
        data, opener, sleep = self.download([URLError(TimeoutError('timed out')), response()])
        self.assertEqual(data, b'example ZIP bytes')
        self.assertEqual(opener.open.call_count, 2)
        self.assertEqual(sleep.call_args_list, [call(1)])

    def test_read_timeout_discards_partial_response_and_recovers(self):
        first = response(error=TimeoutError('The read operation timed out'))
        data, opener, _ = self.download([first, response(b'complete')])
        self.assertEqual(data, b'complete')
        self.assertEqual(opener.open.call_count, 2)
        first.__exit__.assert_called_once()

    def test_short_body_is_retried_before_zip_parsing(self):
        data, opener, _ = self.download([
            response(b'part', headers={'Content-Length': '12'}), response(b'complete')])
        self.assertEqual(data, b'complete')
        self.assertEqual(opener.open.call_count, 2)

    def test_transient_http_failure_retries(self):
        data, opener, _ = self.download([HTTPError(URL, 503, 'unavailable', {}, None), response()])
        self.assertEqual(data, b'example ZIP bytes')
        self.assertEqual(opener.open.call_count, 2)

    def test_exhausted_timeouts_remain_a_reported_attachment_failure(self):
        opener = Mock()
        opener.open.side_effect = TimeoutError('timed out')
        with patch.object(submission_batch, 'build_opener', return_value=opener), \
                patch.object(submission_batch.time, 'sleep') as sleep:
            rows, attachments, _ = submission_batch.discover(URL, {'packing': ''})
        self.assertEqual(opener.open.call_count, 3)
        self.assertEqual(sleep.call_args_list, [call(1), call(2)])
        self.assertEqual(len(rows), 1)
        self.assertIn('failed after 3 attempts', rows[0]['error'])
        self.assertIn('error', attachments[0])

    def test_permanent_http_failure_is_not_retried(self):
        opener = Mock()
        opener.open.side_effect = HTTPError(URL, 404, 'not found', {}, None)
        with patch.object(submission_batch, 'build_opener', return_value=opener), \
                patch.object(submission_batch.time, 'sleep') as sleep, \
                self.assertRaises(HTTPError):
            submission_batch.download_archive(URL)
        self.assertEqual(opener.open.call_count, 1)
        sleep.assert_not_called()

    def test_unapproved_initial_url_is_never_opened(self):
        with patch.object(submission_batch, 'build_opener') as build, \
                self.assertRaises(submission_batch.BatchError):
            submission_batch.download_archive('https://example.org/native-witnesses.zip')
        build.assert_not_called()

    def test_unapproved_final_host_is_not_retried(self):
        opener = Mock()
        opener.open.return_value = response(url='https://example.org/native-witnesses.zip')
        with patch.object(submission_batch, 'build_opener', return_value=opener), \
                patch.object(submission_batch.time, 'sleep') as sleep, \
                self.assertRaisesRegex(submission_batch.BatchError, 'Unapproved'):
            submission_batch.download_archive(URL)
        self.assertEqual(opener.open.call_count, 1)
        sleep.assert_not_called()

    def test_declared_and_actual_size_limits_are_not_retried(self):
        for item in (response(headers={'Content-Length': '9'}), response(b'123456789')):
            opener = Mock()
            opener.open.return_value = item
            with self.subTest(headers=item.headers), \
                    patch.object(submission_batch, 'MAX_DOWNLOAD', 8), \
                    patch.object(submission_batch, 'build_opener', return_value=opener), \
                    patch.object(submission_batch.time, 'sleep') as sleep, \
                    self.assertRaisesRegex(submission_batch.BatchError, 'compressed limit'):
                submission_batch.download_archive(URL)
            self.assertEqual(opener.open.call_count, 1)
            sleep.assert_not_called()


if __name__ == '__main__':
    unittest.main()
