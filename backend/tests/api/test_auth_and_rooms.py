import uuid
import pytest
from app.database.base import Base
from app.database.connection import engine


@pytest.fixture(autouse=True)
async def setup_db():
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


@pytest.mark.asyncio
async def test_auth_and_room_lifecycle(client):
    suffix = uuid.uuid4().hex[:8]
    reg = await client.post(
        "/api/v1/auth/register",
        json={"username": f"user_{suffix}", "email": f"{suffix}@example.com", "password": "secretpassword"},
    )
    assert reg.status_code == 201
    token = reg.json()["access_token"]

    me = await client.get("/api/v1/auth/me", headers={"Authorization": f"Bearer {token}"})
    assert me.status_code == 200
    assert me.json()["username"] == f"user_{suffix}"

    room_res = await client.post(
        "/api/v1/rooms",
        json={"game_id": "uno", "host_name": "Alex"},
    )
    assert room_res.status_code == 201
    code = room_res.json()["code"]

    join_res = await client.post(
        f"/api/v1/rooms/{code}/join",
        json={"player_name": "Sam"},
    )
    assert join_res.status_code == 200
    assert len(join_res.json()["players"]) == 2
