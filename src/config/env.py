"""Environment and base URL resolution."""

import os

from dotenv import load_dotenv

load_dotenv()


def resolve_base_url() -> str:
    if os.getenv("BASE_URL"):
        return os.getenv("BASE_URL", "")
    env = (os.getenv("TTA_ENV") or "qa").lower()
    match env:
        case "api":
            return os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")
        case "dev" | "local":
            return os.getenv("DEV_BASE_URL", "http://localhost:3000")
        case "stg" | "stage" | "staging":
            return os.getenv("STG_BASE_URL", "https://stage.thetestingacademy.com")
        case "prod" | "production":
            return os.getenv("PROD_BASE_URL", "https://app.thetestingacademy.com")
        case _:
            return os.getenv("QA_BASE_URL", "https://app.thetestingacademy.com")


def api_base_url() -> str:
    return os.getenv("API_BASE_URL", "https://restful-booker.herokuapp.com")
