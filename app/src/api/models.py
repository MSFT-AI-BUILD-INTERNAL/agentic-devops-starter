"""Pydantic models for Fleet and Infinite Session features."""

from typing import Any, Literal

from pydantic import BaseModel, Field, model_validator


class FleetItem(BaseModel):
    """Single item in a fleet batch."""

    prompt: str
    system_message: str | None = None


class FleetRequest(BaseModel):
    """Request to start a fleet job."""

    items: list[FleetItem] = Field(..., min_length=1, max_length=20)
    callback_url: str | None = None


class InfiniteSessionRequest(BaseModel):
    """Request for chained reasoning."""

    prompt: str
    iterations: int = Field(default=3, ge=1, le=10)
    system_message: str | None = None
    callback_url: str | None = None


class DecisionQuestionRequest(BaseModel):
    """Structured question answered by a decision model."""

    name: str = Field(min_length=1, max_length=64)
    instructions: str = Field(min_length=1, max_length=2000)
    kind: Literal["boolean", "choice", "score"] = "boolean"
    options: list[str] | None = None
    levels: list[str] | None = None

    @model_validator(mode="after")
    def validate_question_shape(self) -> "DecisionQuestionRequest":
        """Require options and levels only for their matching question kind."""
        if self.kind == "choice" and (self.options is None or len(self.options) < 2):
            raise ValueError("choice questions require at least two options")
        if self.kind == "score" and (self.levels is None or len(self.levels) < 2):
            raise ValueError("score questions require at least two levels")
        if self.kind != "choice" and self.options is not None:
            raise ValueError("options are only valid for choice questions")
        if self.kind != "score" and self.levels is not None:
            raise ValueError("levels are only valid for score questions")
        return self


class DecisionRequest(BaseModel):
    """Prompt and structured questions for the Microsoft decision model."""

    prompt: str = Field(min_length=1, max_length=50_000)
    questions: list[DecisionQuestionRequest] = Field(min_length=1, max_length=32)


class DecisionResponse(BaseModel):
    """Normalized decision model answers."""

    answers: list[dict[str, Any]]
    latency_ms: int = Field(alias="latencyMs")
    model: str
    upstream_model: str | None = Field(default=None, alias="upstreamModel")
    usage: dict[str, Any] | None = None

    model_config = {"populate_by_name": True}


class JobStatusResponse(BaseModel):
    """Response for job status polling."""

    job_id: str
    status: str
    result: str | None = None
    results: list[str] | None = None
    error: str | None = None
    created_at: str
    completed_at: str | None = None



class FileAttachment(BaseModel):
    """Represents a file that has been uploaded to Azure Blob Storage."""

    blob_name: str
    original_filename: str
    content_type: str
    size_bytes: int = Field(ge=1, le=10_485_760)


class UploadResult(BaseModel):
    """Response from a successful file upload."""

    blob_name: str
    original_filename: str
    content_type: str
    size_bytes: int


class TeamsRequest(BaseModel):
    """Request to execute a multi-agent pattern."""

    pattern_id: str
    prompt: str
    max_rounds: int = Field(default=3, ge=1, le=10)
    thread_id: str | None = None
    attachments: list[FileAttachment] | None = None


class PatternInfo(BaseModel):
    """Summary of an agent team pattern for listing."""

    id: str
    name: str
    description: str
    roles: list[str]


class AgentEvent(BaseModel):
    """SSE event emitted during agent team execution."""

    type: str
    agent_role: str | None = None
    round: int | None = None
    delta: str | None = None
    content: str | None = None
    pattern_id: str | None = None
    run_id: str | None = None
    converged: bool | None = None
    summary: str | None = None
    message: str | None = None


class MCPToolResponse(BaseModel):
    """Summary of a tool exposed by the remote MCP server."""

    name: str
    description: str
    input_schema: dict[str, Any]


class DeviceTokenRequest(BaseModel):
    """Request body for the Device Flow token poll endpoint."""

    device_code: str
