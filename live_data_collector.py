
import os
from pathlib import Path

import pandas as pd

PROJECT_DIR = Path(__file__).resolve().parent
LIVE_DATA_FILE = PROJECT_DIR / "live_battery_sensor_data.csv"


def save_sensor_readings(readings):
    """
    Append the latest sensor readings to permanent CSV storage.
    """

    if not readings:
        return

    new_data = pd.DataFrame(readings)

    file_exists = os.path.exists(LIVE_DATA_FILE)

    new_data.to_csv(
        LIVE_DATA_FILE,
        mode="a",
        header=not file_exists,
        index=False
    )


def load_sensor_history():
    """
    Load previously collected sensor readings.
    """

    if not os.path.exists(LIVE_DATA_FILE):
        return []

    try:
        data = pd.read_csv(LIVE_DATA_FILE)

        # Return the latest 500 rows for dashboard display
        data = data.tail(500)

        return data.to_dict(orient="records")

    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return []


def get_sensor_history():
    """
    Return the complete permanently stored dataset.
    """

    if not os.path.exists(LIVE_DATA_FILE):
        return pd.DataFrame()

    try:
        return pd.read_csv(LIVE_DATA_FILE)

    except (pd.errors.EmptyDataError, pd.errors.ParserError):
        return pd.DataFrame()
