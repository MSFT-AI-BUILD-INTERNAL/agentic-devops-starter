"""Async background job manager for Fleet and Infinite Session features."""

from __future__ import annotations

import asyncio
import uuid
from collections.abc import Callable
from datetime import UTC, datetime
from typing import Any

from copilot.session import PermissionHandler
from copilot.session_events import (
    AssistantMessageData,
    AssistantMessageDeltaData,
    SessionErrorData,
    SessionEvent,
    SessionIdleData,
    SessionMcpServersLoadedData,
)

from src.api.models import JobStatusResponse
from src.core.config import settings
from src.core.logging_utils import setup_logging
from src.runtime.mcp_config import build_mcp_servers_config
from src.runtime.skills import get_disabled_skills, get_skill_directories
from src.runtime.state import get_client
from src.runtime.tool_policy import apply_tool_policy
from src.runtime.tools import get_registered_tools

logger = setup_logging(settings.log_level)

_jobs: dict[str, JobStatusResponse] = {}


def create_job() -> str:
    """Create a new job entry with status 'pending', return job_id."""
    job_id = uuid.uuid4().hex[:12]
    _jobs[job_id] = JobStatusResponse(
        job_id=job_id, status="pending", created_at=datetime.now(UTC).isoformat()
    )
    return job_id


def get_job(job_id: str) -> JobStatusResponse | None:
    """Return job status or None if not found."""
    return _jobs.get(job_id)


async def _call_session(prompt: str, system_message: str | None) -> str:
    """Run a single Copilot session call and return the response text."""
    client = get_client()
    sys_content = system_message or "You are a helpful assistant."
    session_kwargs: dict[str, Any] = {
        "model": "auto",
        "permissions": {"on_request": PermissionHandler.approve_all},
        "system_message": {"mode": "replace", "content": sys_content},
        "events": {"streaming": True},
        "skills": {
            "directories": get_skill_directories(),
            "disabled_skills": get_disabled_skills(),
        },
        "tools": {"definitions": get_registered_tools()},
        "mcp": {"servers": build_mcp_servers_config()},
    }
    await apply_tool_policy(session_kwargs)
    session = await client.create_session(**session_kwargs)
    loop = asyncio.get_running_loop()
    idle_event = asyncio.Event()
    result_parts: list[str] = []
    error_msg: str | None = None

    def on_event(event: SessionEvent) -> None:
        nonlocal error_msg
        match event.data:
            case AssistantMessageDeltaData() as delta:
                result_parts.append(delta.delta_content)
            case AssistantMessageData() as data:
                result_parts.append(data.content)
            case SessionErrorData() as err:
                error_msg = str(err)
                loop.call_soon_threadsafe(idle_event.set)
            case SessionIdleData():
                loop.call_soon_threadsafe(idle_event.set)
            case SessionMcpServersLoadedData() as mcp_data:
                servers_info = [
                    {
                        "name": server.name,
                        "status": server.status.value,
                        "error": server.error,
                        "source": server.source,
                    }
                    for server in mcp_data.servers
                ]
                logger.info(
                    "MCP servers loaded servers=%s",
                    servers_info,
                    extra={"mcp_servers": servers_info},
                )

    session.on(on_event)
    await session.send(prompt)
    await asyncio.wait_for(idle_event.wait(), timeout=settings.session_timeout)
    await session.disconnect()

    if error_msg:
        raise RuntimeError(error_msg)
    return "".join(result_parts)


async def _run_job_task(
    job_id: str, task: Callable[[], Any]
) -> None:
    """Execute a job task with unified error handling."""
    job = _jobs[job_id]
    job.status = "running"

    try:
        await task()
        job.status = "completed"
    except Exception as exc:
        job.status = "failed"
        job.error = str(exc)


async def run_fleet(job_id: str, items: list[tuple[str, str | None]]) -> None:
    """Run multiple session calls in parallel (max 20) and collect results."""
    async def fleet_task() -> None:
        semaphore = asyncio.Semaphore(20)

        async def _process(prompt: str, system_message: str | None) -> str:
            async with semaphore:
                return await _call_session(prompt, system_message)

        tasks = [_process(prompt, sys_msg) for prompt, sys_msg in items]
        results = await asyncio.gather(*tasks, return_exceptions=True)

        job = _jobs[job_id]
        job.results = []
        for r in results:
            if isinstance(r, BaseException):
                job.results.append(f"ERROR: {r}")
            else:
                job.results.append(r)

    await _run_job_task(job_id, fleet_task)


async def run_infinite_session(
    job_id: str,
    prompt: str,
    iterations: int,
    system_message: str | None,
) -> None:
    """Run chained session calls where output N becomes prompt N+1."""
    async def infinite_task() -> None:
        current_prompt = prompt
        for _ in range(iterations):
            current_prompt = await _call_session(current_prompt, system_message)

        job = _jobs[job_id]
        job.result = current_prompt

    await _run_job_task(job_id, infinite_task)
