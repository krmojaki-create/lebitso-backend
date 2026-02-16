from __future__ import annotations

from typing import List, Optional

from pydantic import BaseModel


class NamePreferences(BaseModel):
    gender: Optional[str] = None
    origins: List[str] = []
    styles: List[str] = []
    maxLength: Optional[int] = None
    minLength: Optional[int] = None
    meanings: List[str] = []
    numberOfSuggestions: int = 10
    customRequirements: Optional[str] = None


class NameModel(BaseModel):
    id: str
    name: str
    meaning: str
    detailedMeaning: str
    origin: str
    gender: str
    culturalSignificance: List[str]
    pronunciation: str
    popularity: int
    variations: List[str]
    generatedAt: str


class StoryPage(BaseModel):
    pageNumber: int
    text: str
    illustrationPrompt: str


class StoryModel(BaseModel):
    title: str
    parentsPreface: str
    mainStory: str
    closingPromise: str
    createdAt: str
    babyName: str
    pages: List[StoryPage]
    isExtendedStory: bool
    parentsNames: str
    pronouns: str


class StoryRequest(BaseModel):
    babyName: str
    pronouns: str
    nameMeaningOrigin: str
    reasonForName: str
    parentsNames: str
    parentMessage: str
    storySetting: str
    tone: str
    culturalElements: str
    useExtendedFormat: bool = True


class NameDescribeRequest(BaseModel):
    name: str
    gender: Optional[str] = None
    origins: List[str] = []
    styles: List[str] = []
    customRequirements: Optional[str] = None
