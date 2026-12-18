# Serial Debug Tool

A desktop application for monitoring and plotting numeric variables received over
a serial connection. It is built with Python, PySide6, pyqtgraph, and pySerial.

## Features

- Discover serial ports and connect at a selected baud rate.
- Display incoming raw serial messages.
- Automatically discover variables and plot one or more on the same graph.
- Open multiple plots and export each plot's data to CSV.
- Clear collected data or disconnect from the device.

The application's interface currently uses Portuguese labels.

## Requirements

- Python 3.14 or newer.
- A graphical desktop environment.
- A serial device and permission to access its port.
- [uv](https://docs.astral.sh/uv/) for the setup instructions below.

## Installation and launch

From the project directory, install the dependencies and run the application:

```bash
uv sync
uv run serial-debug-tool
```

Alternatively, install the project with `python -m pip install .` in a Python
3.14+ environment, then run `serial-debug-tool`.

## Serial data format

Send one UTF-8 line per measurement, with exactly three comma-separated fields:

```text
variable_name,timestamp_ms,value
```

- `variable_name`: the name shown in the variable sidebar.
- `timestamp_ms`: a numeric timestamp in milliseconds.
- `value`: a numeric measurement.

For example:

```text
temperature,1000,23.5
pressure,1000,101.3
temperature,2000,23.8
pressure,2000,101.2
```

The timestamp is converted to seconds and truncated to an integer, so
measurements within the same second can share a timestamp. Lines that do not
match the format are ignored for plotting but remain visible in the raw log.

## Usage

1. Connect the serial device and start the application.
2. Click **Conectar Dispositivo**, select the serial port and the device's baud
   rate, then click **Conectar**.
3. As valid measurements arrive, variables appear in the sidebar. Select one or
   more variables and click **+ Criar plot**.
4. Use **Exportar CSV** on a plot to save its data, or **✕** to remove it.
5. Use **Limpar Dados** to clear collected data and raw logs, and
   **Desconectar** to close the connection.

Each plot displays up to the latest 1,000 points per variable. CSV exports
include those latest points, grouped by timestamp; missing values are left
empty. Collected data is kept in memory until cleared or the application exits.

If a port cannot be opened, check that the device is connected, the baud rate
matches its configuration, no other application is using the port, and your
user has permission to access it.

## Project structure

```text
src/serial_debug_tool/
├── main.py                 # Application entry point
├── datasource/             # Serial connection and communication registry
├── interface/              # Connection dialog, main window, and plots
└── models/                 # Data points and in-memory storage
```
