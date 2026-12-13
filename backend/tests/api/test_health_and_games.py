import pytest


@pytest.mark.asyncio
async def test_health_check(client):
    res = await client.get("/api/v1/health")
    assert res.status_code == 200
    assert res.json()["status"] == "ok"


@pytest.mark.asyncio
async def test_list_all_30_games(client):
    res = await client.get("/api/v1/games")
    assert res.status_code == 200
    games = res.json()
    assert len(games) == 30
    assert games[0]["id"] == "20-questions"
    assert games[-1]["id"] == "ludo"
