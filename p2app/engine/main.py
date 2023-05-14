# p2app/engine/main.py
#
# ICS 33 Spring 2023
# Project 2: Learning to Fly
#
# An object that represents the engine of the application.
#
# This is the outermost layer of the part of the program that you'll need to build,
# which means that YOU WILL DEFINITE
import sqlite3
from pathlib import Path
import p2app.events
from p2app.events import *

class Engine:
    """An object that represents the application's engine, whose main role is to
    process events sent to it by the user interface, then generate events that are
    sent back to the user interface in response, allowing the user interface to be
    unaware of any details of how the engine is implemented.
    """

    def __init__(self):
        """Initializes the engine"""
        self.connection = None  # We'll store our database connection here

    def open_database(self, db_path):
        """Opens a connection to the database at the given path."""
        db_path = Path('C:\\Users\\Youssef\\Desktop\\airport.db')
        try:
            self.connection = sqlite3.connect(db_path)
            return DatabaseOpenedEvent(db_path)
        except Exception as e:
            return DatabaseOpenFailedEvent(str(e))

    def close_database(self):
        """Closes the current database connection."""
        if self.connection is not None:
            self.connection.close()
            self.connection = None
            return DatabaseClosedEvent()

    def process_event(self, event):
        """A generator function that processes one event sent from the user interface,
        yielding zero or more events in response."""
        db_path = Path('C:\\Users\\Youssef\\Desktop\\airport.db')
        if isinstance(event, QuitInitiatedEvent):
            yield EndApplicationEvent()
        elif isinstance(event, OpenDatabaseEvent):
            yield self.open_database(db_path)
        elif isinstance(event, CloseDatabaseEvent):
            yield self.close_database()