# TranslatorApp

Aplicación de escritorio para detectar texto en pantalla en tiempo real y traducir automáticamente la palabra bajo el cursor.

## Tecnologías

- Python
- PySide6
- OpenCV
- MSS
- PaddleOCR (temporalmente)
- SQLite

## Project Architecture

- Layered Architecture  

## Core

- Contains the core logic and calculations required by the translator.

## GUI

- Contains the graphical user interface and user interaction components.

## services

- Contains the application services used by the translator.

## Cursor region capture

The capture service records the virtual desktop with its absolute origin, including negative coordinates on multi-monitor layouts. The region detector selects a bounded 640 by 240 pixel crop around the cursor (clamped to the screen edges). OCR determines whether that crop contains readable text.

## Tests

Run the unit suite with `python -m unittest discover -s tests/unit -v`. See [testing documentation](docs/testing.md).

## Running in the system tray

Run the application with `python main.py`. It starts with translation active in the system tray. Use the tray menu to activate or deactivate translation and to exit the application. Double-clicking the icon toggles translation activity.
