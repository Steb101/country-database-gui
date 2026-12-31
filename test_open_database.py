import sqlite3
import tempfile
import unittest
from pathlib import Path

from p2app.engine import Engine
from p2app.events import (DatabaseOpenedEvent, DatabaseOpenFailedEvent,
                          OpenDatabaseEvent)


SCHEMA = Path(__file__).with_name('schema.sql')


class OpenDatabaseTest(unittest.TestCase):
    def setUp(self):
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.directory = Path(directory.name)
        self.engine = Engine()
        self.addCleanup(self.engine.close_database)

    def _open(self, path):
        event, = self.engine.process_event(OpenDatabaseEvent(path))
        return event

    def test_opens_the_selected_file(self):
        path = self.directory / 'chosen.db'
        connection = sqlite3.connect(path)
        connection.executescript(SCHEMA.read_text(encoding = 'utf-8'))
        connection.close()

        event = self._open(path)

        self.assertIsInstance(event, DatabaseOpenedEvent)
        self.assertEqual(event.path(), path)

    def test_rejects_missing_file_without_creating_it(self):
        path = self.directory / 'missing.db'

        self.assertIsInstance(self._open(path), DatabaseOpenFailedEvent)
        self.assertFalse(path.exists())
        self.assertIsNone(self.engine.connection)

    def test_rejects_file_that_is_not_a_database(self):
        path = self.directory / 'notes.txt'
        path.write_text('not a database\n' * 100)

        self.assertIsInstance(self._open(path), DatabaseOpenFailedEvent)
        self.assertIsNone(self.engine.connection)

    def test_rejects_database_without_the_expected_tables(self):
        path = self.directory / 'other.db'
        connection = sqlite3.connect(path)
        connection.execute('CREATE TABLE unrelated (id INTEGER)')
        connection.close()

        self.assertIsInstance(self._open(path), DatabaseOpenFailedEvent)
        self.assertIsNone(self.engine.connection)


if __name__ == '__main__':
    unittest.main()
