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
        self.connection = None

    def open_database(self, db_path):
        """Opens a connection to the database at the given path."""
        db_path = Path('airport.db')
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

    def search_continent(self, code, name):
        cursor = self.connection.cursor()
        select = "SELECT continent_id, continent_code, name "
        From = "FROM continent "
        where = "WHERE continent_code = ? OR name = ? "
        query = select + From + where
        cursor.execute(query, (code, name))
        for row in cursor:
            yield ContinentSearchResultEvent(Continent(*row))


    def load_continent(self, code):
        cursor = self.connection.cursor()
        select = "SELECT continent_id, continent_code, name "
        From = "FROM continent "
        where = "WHERE continent_id = ?"

        query = select + From + where
        cursor.execute(query, (code,))
        row = cursor.fetchone()
        if row is None:
            print(f"No continent found with code {code}")
        else:
            yield ContinentLoadedEvent(Continent(*row))

    def save_continent(self, continent):
        cursor = self.connection.cursor()
        update = "UPDATE continent "
        sett = "SET continent_code=?, "
        name = "name=? WHERE continent_id=?"
        query = update + sett  + name
        try:
            cursor.execute(query, (continent.continent_code, continent.name, continent.continent_id))
            self.connection.commit()
            yield ContinentSavedEvent(continent)
        except sqlite3.Error as e:
            yield SaveContinentFailedEvent(f"Failed to save information: {e}")

    def save_new_continent(self, continent):
        cursor = self.connection.cursor()
        statement = "INSERT INTO "
        continued = "continent (continent_code, name) VALUES (?, ?)"
        query = statement + continued
        try:
            cursor.execute(query, (continent.continent_code, continent.name))
            self.connection.commit()
            new_id = cursor.lastrowid
            saved_continent = Continent(new_id, continent.continent_code, continent.name)
            yield ContinentSavedEvent(saved_continent)
        except sqlite3.Error as e:
            yield SaveContinentFailedEvent(f"Failed to save continent: {e}")

    def search_country(self, country_code, name):
        cursor = self.connection.cursor()
        select = "SELECT * FROM "
        where = "country WHERE country_code = ? OR name = ?"
        query = select + where
        try:
            cursor.execute(query, (country_code, name))
            result = cursor.fetchone()
            if result:
                # Unpack the result into a Country object
                country = Country(*result)
                yield CountrySearchResultEvent(country)
            else:
                print("error")
        except sqlite3.Error as e:
            yield SaveCountryFailedEvent(F'failed to search country')

    def load_country(self, country_id):
        cursor = self.connection.cursor()
        select = "SELECT * FROM "
        where = "country WHERE country_id = ?"
        query = select + where
        cursor.execute(query, (country_id,))
        result = cursor.fetchone()
        if result:
            country = Country(*result)
            yield CountryLoadedEvent(country)



    def save_country(self, country):
        cursor = self.connection.cursor()
        query = "INSERT OR REPLACE INTO country (country_id, country_code, name, continent_id, wikipedia_link, keywords) VALUES (?, ?, ?, ?, ?, ?)"
        try:
            cursor.execute(query, (
            country.country_id, country.country_code, country.name, country.continent_id,
            country.wikipedia_link, country.keywords))
            self.connection.commit()
            yield CountrySavedEvent(country)
        except sqlite3.Error as e:
            yield SaveCountryFailedEvent(F'Failed to save country: {str(e)}')

    def new_country(self, country):
        cursor = self.connection.cursor()
        query = "INSERT INTO " + "country (country_code, name, continent_id, wikipedia_link, keywords) VALUES (?, ?, ?, ?, ?)"
        try:
            cursor.execute(query, (
            country.country_code, country.name, country.continent_id, country.wikipedia_link,
            country.keywords))
            self.connection.commit()
            yield CountrySavedEvent(country)
        except sqlite3.Error as e:
            yield SaveCountryFailedEvent(F'Failed to save new country: {str(e)}')




    def process_event(self, event):
        """A generator function that processes one event sent from the user interface,
        yielding zero or more events in response."""
        db_path = Path('airport.db')
        if isinstance(event, QuitInitiatedEvent):
            yield EndApplicationEvent()
        elif isinstance(event, OpenDatabaseEvent):
            yield self.open_database(db_path)
        elif isinstance(event, CloseDatabaseEvent):
            yield self.close_database()
        elif isinstance(event, StartContinentSearchEvent):
            yield from self.search_continent(event.continent_code(), event.name())
        elif isinstance(event, LoadContinentEvent):
            code = (event.continent_id())
            yield from self.load_continent(code)
        elif isinstance(event, SaveContinentEvent):
            yield from self.save_continent(event.continent())
        elif isinstance(event, SaveNewContinentEvent):
            yield from self.save_new_continent(event.continent())
        elif isinstance(event, StartCountrySearchEvent):
            yield from self.search_country(event.country_code(), event.name())
        elif isinstance(event, LoadCountryEvent):
            yield from self.load_country(event.country_id())
        elif isinstance(event, SaveCountryEvent):
            yield from self.save_country(event.country())
        elif isinstance(event, SaveNewCountryEvent):
            yield from self.new_country(event.country())

