# Country Database GUI

The data engine behind an event-driven Tkinter app for browsing and editing continents, countries and regions in SQLite.

**Write-up and live demo:** https://steb.inc/projects/country-database-gui

## About

A desktop app for searching and editing a geographic database. The GUI and event bus were provided; the work here is the engine: it receives events from the views (open database, search, load, save, create), runs the matching SQL against SQLite, and replies with result or error events.

## Highlights

- Event-driven engine that answers view events with generator-based replies
- Parameterized SQLite queries for search, load, insert and update
- Errors returned as events instead of crashing the GUI

## Tech

Python · SQLite · Tkinter · Event bus

## Run it

```bash
python project2.py      # then File → Open Database… and pick a SQLite file built from schema.sql
```

## Credits

Author: Youssef Dessouky.

Starter code (GUI, events and schema) was provided by the course; the implementation here is `p2app/engine/main.py`.

---

Built at UC Irvine (2024).
