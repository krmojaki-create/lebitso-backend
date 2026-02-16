from __future__ import annotations

from fastapi import APIRouter, Depends, HTTPException

from app.core.auth import get_current_user
from app.models import NameDescribeRequest, NamePreferences, StoryRequest
from app.services.ai import describe_name, generate_names, generate_story

router = APIRouter(
    prefix="/ai",
    tags=["ai"],
    dependencies=[Depends(get_current_user)],
)


@router.post("/name-generate")
async def name_generate(
    preferences: NamePreferences,
):
    try:
        return generate_names(preferences)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate names: {str(exc)}")


@router.post("/name-describe")
async def name_describe(
    request: NameDescribeRequest,
):
    try:
        return describe_name(request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to describe name: {str(exc)}")


@router.post("/story-generate")
async def story_generate(
    story_request: StoryRequest,
):
    try:
        return generate_story(story_request)
    except Exception as exc:
        raise HTTPException(status_code=500, detail=f"Failed to generate story: {str(exc)}")
