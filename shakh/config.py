"""Runtime settings: SSM Parameter Store first, .env / environment second."""

from __future__ import annotations

import os
from dataclasses import dataclass

from dotenv import load_dotenv

from shakh import strings as S

AWS_REGION = "us-east-1"
PARAM_DATABASE_URL = "/DATABASE_URL"
PARAM_ARBITER = "/CHIEF_ARBITER"
ENV_ARBITER = "CHIEF_ARBITER"


@dataclass(frozen=True)
class Settings:
    database_url: str
    arbiter: str
    host: str = "0.0.0.0"
    port: int = 8080
    insert_interval: float = 5.0
    max_rows: int = 20
    egress_url: str = "http://example.com"
    egress_interval: float = 10.0
    egress_timeout: float = 3.0
    source: str = "env"

    @property
    def db_enabled(self) -> bool:
        return bool(self.database_url)


def _from_ssm() -> tuple[str, str]:
    """Fetch both parameters in one call; raise if anything is off."""
    import boto3  # imported lazily so a missing SDK degrades to .env

    ssm = boto3.client("ssm", region_name=AWS_REGION)
    resp = ssm.get_parameters(Names=[PARAM_DATABASE_URL, PARAM_ARBITER], WithDecryption=True)
    if resp.get("InvalidParameters"):
        raise RuntimeError(f"invalid parameters: {resp['InvalidParameters']}")
    found = {p["Name"]: str(p.get("Value", "")).strip() for p in resp.get("Parameters", [])}
    db_url, arbiter = found.get(PARAM_DATABASE_URL, ""), found.get(PARAM_ARBITER, "")
    if not db_url or not arbiter:
        raise RuntimeError("missing SSM values")
    return db_url, arbiter


def _from_env() -> tuple[str, str]:
    load_dotenv()
    return os.getenv("DATABASE_URL", "").strip(), os.getenv(ENV_ARBITER, "").strip()


def load_settings() -> Settings:
    try:
        db_url, arbiter = _from_ssm()
        source = "ssm"
        print(S.LOG_SSM_OK)
    except Exception as exc:  # noqa: BLE001 — any SSM/SDK/credentials failure means "use .env"
        print(f"{S.LOG_SSM_FALLBACK} ({exc!r})")
        db_url, arbiter = _from_env()
        source = "env"
    env = os.environ
    return Settings(
        database_url=db_url,
        arbiter=arbiter,
        host=env.get("HOST", "0.0.0.0"),
        port=int(env.get("PORT", "8080")),
        insert_interval=float(env.get("INSERT_INTERVAL_SEC", "5")),
        max_rows=int(env.get("MAX_ROWS", "20")),
        egress_url=env.get("EGRESS_TEST_URL", "http://example.com").strip(),
        egress_interval=float(env.get("EGRESS_TEST_INTERVAL_SEC", "10")),
        egress_timeout=float(env.get("EGRESS_TEST_TIMEOUT_SEC", "3")),
        source=source,
    )
