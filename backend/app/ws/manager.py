import asyncio
import contextlib
import json
from collections import defaultdict
from typing import Any

from redis.asyncio import Redis
from starlette.websockets import WebSocket


class ConnectionManager:
    def __init__(self) -> None:
        self.active_connections: dict[str, list[WebSocket]] = defaultdict(list)
        self._lock = asyncio.Lock()

    async def connect(self, user_id: str, websocket: WebSocket) -> None:
        await websocket.accept()
        async with self._lock:
            self.active_connections[user_id].append(websocket)

    async def disconnect(self, user_id: str, websocket: WebSocket) -> None:
        async with self._lock:
            connections = self.active_connections.get(user_id, [])
            if websocket in connections:
                connections.remove(websocket)
            if not connections and user_id in self.active_connections:
                del self.active_connections[user_id]

    async def send_to_user(self, user_id: str, message: dict[str, Any]) -> None:
        async with self._lock:
            connections = list(self.active_connections.get(user_id, []))
        stale_connections: list[WebSocket] = []
        for websocket in connections:
            try:
                await websocket.send_json(message)
            except Exception:
                stale_connections.append(websocket)
        for websocket in stale_connections:
            await self.disconnect(user_id, websocket)

    async def redis_subscriber(self, redis: Redis) -> None:
        pubsub = redis.pubsub()
        await pubsub.subscribe("farm:growth_events")
        try:
            async for message in pubsub.listen():
                if message.get("type") != "message":
                    continue
                raw_data = message.get("data")
                try:
                    event = json.loads(raw_data)
                except (TypeError, json.JSONDecodeError):
                    continue
                user_id = event.get("user_id")
                if user_id:
                    await self.send_to_user(str(user_id), event)
        except asyncio.CancelledError:
            raise
        finally:
            with contextlib.suppress(Exception):
                await pubsub.unsubscribe("farm:growth_events")
                await pubsub.close()


manager = ConnectionManager()
