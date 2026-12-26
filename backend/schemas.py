"""Pydantic request/response schemas for StudyTube API."""

from pydantic import BaseModel, Field


class RegisterRequest(BaseModel):
    display_name: str = Field(..., min_length=1, max_length=80)
    username: str = Field(..., min_length=3, max_length=40)
    password: str = Field(..., min_length=4, max_length=100)


class LoginRequest(BaseModel):
    username: str = Field(..., min_length=1, max_length=40)
    password: str = Field(..., min_length=1, max_length=100)


class AddPlaylistRequest(BaseModel):
    name: str = Field(..., min_length=1, max_length=250)
    url: str = Field(..., min_length=10, max_length=500)


class SaveOneShotRequest(BaseModel):
    video_id: str = Field(..., min_length=5, max_length=50)
    title: str = Field(..., min_length=1, max_length=300)
    channel_title: str = ""
    thumbnail: str = ""
    description: str = ""
    duration_seconds: int = 0
    duration_label: str = ""


class StudyStartRequest(BaseModel):
    playlist_id: int | None = None
    video_id: int | None = None
    one_shot_id: int | None = None


class StudyHeartbeatRequest(BaseModel):
    session_id: int
    playing: bool = True


class StudySessionIdRequest(BaseModel):
    session_id: int


class NoteUpdateRequest(BaseModel):
    content: str = ""


class VisitRequest(BaseModel):
    visitor_id: str = Field(..., min_length=6, max_length=100)
