from __future__ import annotations

import json
import uuid
from datetime import datetime
from typing import List, Optional

from fastapi import HTTPException
from openai import OpenAI

from app.core.config import OPENAI_API_KEY, OPENAI_MODEL
from app.models import NameDescribeRequest, NamePreferences, StoryPage, StoryRequest

_client: OpenAI | None = None


def _get_client() -> OpenAI:
    global _client
    if _client is None:
        if not OPENAI_API_KEY:
            raise HTTPException(status_code=500, detail="OpenAI API key not configured")
        _client = OpenAI(api_key=OPENAI_API_KEY)
    return _client


def build_name_generation_prompt(preferences: NamePreferences) -> str:
    prompt = f"Generate {preferences.numberOfSuggestions or 10} baby names with the following criteria:\n\n"

    if preferences.gender:
        prompt += f"Gender: {preferences.gender}\n"
    if preferences.origins:
        prompt += f"Origins: {', '.join(preferences.origins)}\n"
    if preferences.styles:
        prompt += f"Styles: {', '.join(preferences.styles)}\n"
    if preferences.meanings:
        prompt += f"Meanings: {', '.join(preferences.meanings)}\n"
    if preferences.minLength:
        prompt += f"Minimum length: {preferences.minLength} letters\n"
    if preferences.maxLength:
        prompt += f"Maximum length: {preferences.maxLength} letters\n"
    if preferences.customRequirements:
        prompt += f"\nAdditional: {preferences.customRequirements}\n"

    prompt += """\nReturn ONLY a JSON array with this exact structure for each name:
[
  {
    "name": "string",
    "meaning": "brief meaning",
    "detailedMeaning": "1-2 sentences",
    "origin": "culture/language",
    "gender": "boy/girl/neutral",
    "culturalSignificance": ["fact1", "fact2", "fact3"],
    "pronunciation": "phonetic",
    "popularity": 50,
    "variations": ["var1", "var2"]
  }
]"""

    return prompt


def build_name_description_prompt(
    name: str,
    gender: Optional[str],
    origins: List[str],
    styles: List[str],
    customRequirements: Optional[str],
) -> str:
    prompt = f"""Research and provide ACCURATE information about the baby name "{name}".\n"""
    if gender:
        prompt += f"Expected gender: {gender}\n"
    if origins:
        prompt += f"Possible origins: {', '.join(origins)}\n"
    if styles:
        prompt += f"Possible styles: {', '.join(styles)}\n"
    if customRequirements:
        prompt += f"Additional info: {customRequirements}\n"

    prompt += f"""
Return ONLY a single JSON object (not an array) with this structure:
{{
  "name": "{name}",
  "meaning": "brief meaning",
  "detailedMeaning": "1-2 sentences with cultural context",
  "origin": "specific culture/language",
  "gender": "boy/girl/neutral",
  "culturalSignificance": ["fact1", "fact2", "fact3"],
  "pronunciation": "phonetic guide",
  "popularity": 50,
  "variations": ["var1", "var2"]
}}"""

    return prompt


def build_story_prompt(request: StoryRequest) -> str:
    page_count = "24-32 pages" if request.useExtendedFormat else "4 parts"

    prompt = f"""Create a personalized baby story with these details:

Baby Name: {request.babyName}
Pronouns: {request.pronouns}
Name Meaning: {request.nameMeaningOrigin}
Reason for Name: {request.reasonForName}
Parents: {request.parentsNames}
Parent Message: {request.parentMessage}
Setting: {request.storySetting}
Tone: {request.tone}
Cultural Elements: {request.culturalElements}

Format: {page_count}

Return ONLY JSON with this structure:
{{
  "title": "string",
  "parentsPreface": "string",
  "mainStory": "string",
  "closingPromise": "string",
  "babyName": "{request.babyName}",
  "parentsNames": "{request.parentsNames}",
  "pronouns": "{request.pronouns}",
  "isExtendedStory": {str(request.useExtendedFormat).lower()},
  "pages": [
    {{
      "pageNumber": 1,
      "text": "page text (30-50 words)",
      "illustrationPrompt": "detailed prompt for image generation"
    }}
  ]
}}"""

    return prompt


def parse_json_response(response_text: str) -> dict | list:
    cleaned = response_text.strip()
    if cleaned.startswith("```json"):
        cleaned = cleaned[7:]
    if cleaned.startswith("```"):
        cleaned = cleaned[3:]
    if cleaned.endswith("```"):
        cleaned = cleaned[:-3]

    cleaned = cleaned.strip()

    try:
        return json.loads(cleaned)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Failed to parse JSON response: {str(exc)}\nResponse: {response_text}")


def parse_names_response(json_data: dict | list) -> List[dict]:
    names = json_data if isinstance(json_data, list) else [json_data]

    return [
        {
            "id": str(uuid.uuid4()),
            **name,
            "generatedAt": datetime.now().isoformat(),
        }
        for name in names
    ]


def parse_name_description(json_data: dict) -> dict:
    return {
        "id": str(uuid.uuid4()),
        **json_data,
        "generatedAt": datetime.now().isoformat(),
    }


def parse_story_response(json_data: dict) -> dict:
    if "pages" in json_data and json_data["pages"]:
        pages = []
        for page in json_data["pages"]:
            if isinstance(page, dict):
                pages.append(StoryPage(**page))
            else:
                pages.append(page)
        json_data["pages"] = pages
    else:
        json_data["pages"] = []

    return {
        **json_data,
        "createdAt": datetime.now().isoformat(),
    }


def generate_names(preferences: NamePreferences) -> dict:
    client = _get_client()
    prompt = build_name_generation_prompt(preferences)

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a baby name expert. Return ONLY valid JSON array. No markdown, no code blocks, just JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.8,
    )

    response_text = response.choices[0].message.content or ""
    names_json = parse_json_response(response_text)
    names = parse_names_response(names_json)

    return {"names": names, "count": len(names)}


def describe_name(request: NameDescribeRequest) -> dict:
    client = _get_client()
    prompt = build_name_description_prompt(
        request.name,
        request.gender,
        request.origins,
        request.styles,
        request.customRequirements,
    )

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are a name etymology expert. Return ONLY valid JSON object. No markdown, no code blocks, just JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.7,
    )

    response_text = response.choices[0].message.content or ""
    name_json = parse_json_response(response_text)
    return parse_name_description(name_json)


def generate_story(story_request: StoryRequest) -> dict:
    client = _get_client()
    prompt = build_story_prompt(story_request)

    response = client.chat.completions.create(
        model=OPENAI_MODEL,
        messages=[
            {
                "role": "system",
                "content": "You are an award-winning children's book author. Return ONLY valid JSON object. No markdown, no code blocks, just JSON.",
            },
            {"role": "user", "content": prompt},
        ],
        temperature=0.9,
    )

    response_text = response.choices[0].message.content or ""
    story_json = parse_json_response(response_text)
    return parse_story_response(story_json)
