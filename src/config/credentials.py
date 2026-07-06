"""TTACart login credentials sourced from .env."""

import os

credentials = {
    "standard_user": os.getenv("STANDARD_USER", ""),
    "password": os.getenv("TTA_SECRET", ""),
}
