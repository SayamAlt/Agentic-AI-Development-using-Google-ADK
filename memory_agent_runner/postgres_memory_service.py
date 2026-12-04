from __future__ import annotations

import hashlib
import time
import unicodedata
from collections.abc import Mapping, Sequence
from datetime import datetime
from typing import TYPE_CHECKING

import asyncpg
from google.genai import types
from typing_extensions import override

from google.adk.memory.base_memory_service import BaseMemoryService, SearchMemoryResponse
from google.adk.memory.memory_entry import MemoryEntry

if TYPE_CHECKING:
    from google.adk.events.event import Event
    from google.adk.sessions.session import Session


_SCHEMA_VERSION = "1"
_DEFAULT_MAX_RESULTS = 50
_DEFAULT_MAX_EVENT_BYTES = 262_144
_UNKNOWN_SESSION_ID = "__unknown_session_id__"

_CREATE_SCHEMA_SQL = """
CREATE TABLE IF NOT EXISTS adk_memory_metadata (
    key   TEXT PRIMARY KEY,
    value TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS memory_events (
    id           BIGSERIAL PRIMARY KEY,
    app_name     TEXT             NOT NULL,
    user_id      TEXT             NOT NULL,
    session_id   TEXT             NOT NULL,
    event_id     TEXT             NOT NULL,
    author       TEXT             NOT NULL,
    timestamp    DOUBLE PRECISION NOT NULL,
    content_json TEXT             NOT NULL,
    search_text  TEXT             NOT NULL,
    UNIQUE (app_name, user_id, session_id, event_id)
);

CREATE INDEX IF NOT EXISTS idx_memory_events_scope
    ON memory_events (app_name, user_id, timestamp DESC);

CREATE INDEX IF NOT EXISTS idx_memory_events_fts
    ON memory_events USING GIN (to_tsvector('english', search_text));
"""


class PostgresMemoryService(BaseMemoryService):
    """ Persistent ADK memory service backed by PostgreSQL via asyncpg. """

    def __init__(
        self,
        dsn: str,
        *,
        max_event_bytes: int = _DEFAULT_MAX_EVENT_BYTES,
        max_results: int = _DEFAULT_MAX_RESULTS,
    ) -> None:
        self._dsn = dsn
        self._max_event_bytes = max_event_bytes
        self._max_results = max_results
        self._schema_ready = False

    async def _get_conn(self) -> asyncpg.Connection:
        conn = await asyncpg.connect(self._dsn)
        if not self._schema_ready:
            await conn.execute(_CREATE_SCHEMA_SQL)
            await conn.execute(
                "INSERT INTO adk_memory_metadata (key, value) VALUES ($1, $2)"
                " ON CONFLICT (key) DO NOTHING",
                "schema_version",
                _SCHEMA_VERSION,
            )
            self._schema_ready = True
        return conn

    @override
    async def add_session_to_memory(self, session: Session) -> None:
        await self.add_events_to_memory(
            app_name=session.app_name,
            user_id=session.user_id,
            events=session.events,
            session_id=session.id,
        )

    @override
    async def add_events_to_memory(
        self,
        *,
        app_name: str,
        user_id: str,
        events: Sequence[Event],
        session_id: str | None = None,
        custom_metadata: Mapping[str, object] | None = None,
    ) -> None:
        scoped_session_id = session_id or _UNKNOWN_SESSION_ID
        rows: list[tuple] = []

        for event in events:
            if not event.content or not event.content.parts:
                continue
            search_text = _extract_event_text(event)
            if not search_text:
                continue
            search_text = unicodedata.normalize("NFC", search_text).lower()
            search_text = _truncate_bytes(search_text, self._max_event_bytes)

            ts = float(event.timestamp if event.timestamp is not None else time.time())
            author = event.author or ""
            content_json = event.content.model_dump_json(exclude_none=True)

            if event.id:
                event_id = event.id
            else:
                payload = f"{author}:{ts}:{content_json}".encode()
                event_id = hashlib.sha256(payload).hexdigest()[:32]

            rows.append((
                app_name, user_id, scoped_session_id, event_id,
                author, ts, content_json, search_text,
            ))

        if not rows:
            return

        conn = await self._get_conn()
        try:
            await conn.executemany(
                """
                INSERT INTO memory_events
                    (app_name, user_id, session_id, event_id,
                     author, timestamp, content_json, search_text)
                VALUES ($1, $2, $3, $4, $5, $6, $7, $8)
                ON CONFLICT (app_name, user_id, session_id, event_id)
                DO UPDATE SET
                    author       = EXCLUDED.author,
                    timestamp    = EXCLUDED.timestamp,
                    content_json = EXCLUDED.content_json,
                    search_text  = EXCLUDED.search_text
                """,
                rows,
            )
        finally:
            await conn.close()

    @override
    async def search_memory(
        self,
        *,
        app_name: str,
        user_id: str,
        query: str,
    ) -> SearchMemoryResponse:
        if not query or not query.strip():
            return SearchMemoryResponse()

        conn = await self._get_conn()
        try:
            rows = await conn.fetch(
                """
                SELECT id, session_id, event_id, author, timestamp, content_json
                FROM memory_events
                WHERE app_name = $1
                  AND user_id  = $2
                  AND to_tsvector('english', search_text)
                      @@ plainto_tsquery('english', $3)
                ORDER BY
                    ts_rank(to_tsvector('english', search_text),
                            plainto_tsquery('english', $3)) DESC,
                    timestamp DESC
                LIMIT $4
                """,
                app_name, user_id, query, self._max_results,
            )
        finally:
            await conn.close()

        return SearchMemoryResponse(
            memories=[_row_to_memory_entry(row) for row in rows]
        )


def _extract_event_text(event: Event) -> str:
    if not event.content or not event.content.parts:
        return ""
    parts = []
    for part in event.content.parts:
        if not part.text:
            continue
        if getattr(part, "thought", False):
            continue
        text = part.text.replace("\n", " ").strip()
        if text:
            parts.append(text)
    return " ".join(parts)


def _truncate_bytes(text: str, max_bytes: int) -> str:
    encoded = text.encode("utf-8")
    if len(encoded) <= max_bytes:
        return text
    return encoded[:max_bytes].decode("utf-8", errors="ignore")


def _row_to_memory_entry(row: asyncpg.Record) -> MemoryEntry:
    content = types.Content.model_validate_json(row["content_json"])
    return MemoryEntry(
        id=str(row["id"]),
        content=content,
        author=row["author"] or None,
        timestamp=datetime.fromtimestamp(row["timestamp"]).isoformat(),
        custom_metadata={
            "session_id": row["session_id"],
            "event_id":   row["event_id"],
        },
    )