import json
import time
import uuid

import pytest
from fastapi.testclient import TestClient
from sqlalchemy import select

from headset_server import create_app
from headset_server.config import Settings
from headset_server.db import Event

ADMIN = "test-admin-token"


@pytest.fixture
def settings(tmp_path) -> Settings:
    return Settings(
        database_url=f"sqlite+aiosqlite:///{tmp_path}/test.db",
        admin_token=ADMIN,
        offline_after_s=1,
        state_snapshot_s=1,
        hello_timeout_s=1.0,
        dashboard_dir=str(tmp_path / "no-dashboard"),
        auth_enabled=False,
        auth_file=str(tmp_path / "auth.json"),
    )


@pytest.fixture
def client(settings):
    with TestClient(create_app(settings)) as c:
        yield c


def register(client: TestClient, serial: str = "SERIAL-1", label: str = "Шлем 01") -> dict:
    r = client.post(
        "/api/headsets",
        json={"label": label, "serial": serial},
        headers={"Authorization": f"Bearer {ADMIN}"},
    )
    assert r.status_code == 200, r.text
    return r.json()


def hello(creds: dict) -> str:
    return json.dumps(
        {"type": "hello", "headsetId": creds["headsetId"], "token": creds["token"], "agentVersion": "0.0.1"}
    )


def heartbeat(battery: int = 77, current_pkg: str | None = "com.Anvio.CityZ") -> str:
    return json.dumps(
        {
            "type": "heartbeat",
            "battery": battery,
            "charging": False,
            "currentPkg": current_pkg,
            "adb": "waiting_confirmation",
            "sleepDisabled": True,
        }
    )


def wait_for(fn, timeout=5.0):
    """Repeat fn until it returns a true value. After the timeout, return the last value: the assert shows it."""
    end = time.time() + timeout
    while True:
        value = fn()
        if value or time.time() > end:
            return value
        time.sleep(0.02)


def settle(client: TestClient, ws, timeout: float = 5.0) -> None:
    """
    Wait until the server has handled everything sent to ws. A fixed sleep is not enough on a slow disk.
    The server handles messages of one agent in order. So we send a marker event last and wait
    until it is in the event log.
    """
    kind = f"test_marker_{uuid.uuid4().hex}"
    ws.send_text(json.dumps({"type": "event", "kind": kind, "payload": {}}))

    async def logged() -> bool:
        async with client.app.state.session_factory() as s:
            return await s.scalar(select(Event.id).where(Event.type == kind)) is not None

    assert wait_for(lambda: client.portal.call(logged), timeout), "the server did not handle the messages in time"
