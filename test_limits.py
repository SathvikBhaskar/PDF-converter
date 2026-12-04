"""Smoke tests with synthetic documents and an isolated SQLite database."""

import base64
import importlib
import tempfile
import unittest
from io import BytesIO
from pathlib import Path
from unittest.mock import patch

import pymupdf

import database


class EasyPDFTests(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.temp = tempfile.TemporaryDirectory()
        cls.addClassCleanup(cls.temp.cleanup)
        patcher = patch.object(database, 'DB_NAME', str(Path(cls.temp.name) / 'usage.db'))
        patcher.start()
        cls.addClassCleanup(patcher.stop)
        cls.app = importlib.import_module('app').app
        cls.app.testing = True

    def setUp(self):
        conn = database.get_connection()
        with conn:
            conn.execute('DELETE FROM usage_logs')
        self.client = self.app.test_client()
        self.pdf = self.client.get('/organize-sample').data

    def post_pdf(self, url, pdf=None, **fields):
        return self.client.post(
            url, data={'file': (BytesIO(self.pdf if pdf is None else pdf), 'sample.pdf'), **fields},
            content_type='multipart/form-data',
        )

    def test_pages_and_health(self):
        self.assertEqual(self.client.get('/health').json, {'status': 'ok'})
        page = self.client.get('/organize-pdf')
        self.assertEqual(page.status_code, 200)
        self.assertIn(b'Try sample PDF', page.data)

    def test_thumbnails(self):
        response = self.post_pdf('/organize-upload')
        self.assertEqual(response.status_code, 200)
        self.assertEqual(len(response.json['pages']), 3)
        for image in response.json['pages']:
            self.assertTrue(base64.b64decode(image).startswith(b'\x89PNG\r\n'))

    def test_reorder_and_remove(self):
        response = self.post_pdf('/organize-save', order=['2', '0'])
        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.mimetype, 'application/pdf')
        self.assertIn('EasyPDF-organized.pdf', response.headers['Content-Disposition'])
        self.assertEqual(response.headers['Cache-Control'], 'no-store')
        with pymupdf.open(stream=response.data, filetype='pdf') as doc:
            self.assertEqual([page.get_text().splitlines()[0] for page in doc], ['PAGE 3', 'PAGE 1'])

    def test_invalid_page_order(self):
        for order in ([], ['x'], ['0', 'x'], ['0', '0'], ['3'], ['-1']):
            with self.subTest(order=order):
                self.assertEqual(self.post_pdf('/organize-save', order=order).status_code, 400)

    def test_bad_pdf(self):
        self.assertEqual(self.post_pdf('/organize-upload', b'not a pdf').status_code, 400)

    def test_page_limit(self):
        with pymupdf.open() as doc:
            for _ in range(51):
                doc.new_page()
            pdf = doc.tobytes()
        self.assertEqual(self.post_pdf('/organize-upload', pdf).status_code, 400)

    def test_guest_limit(self):
        for _ in range(10):
            self.assertEqual(self.post_pdf('/organize-upload').status_code, 200)
        self.assertEqual(self.post_pdf('/organize-upload').status_code, 403)


if __name__ == '__main__':
    unittest.main()
