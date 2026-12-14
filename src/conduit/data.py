"""Test data builders. Every value is unique per call so parallel runs never collide."""

import uuid
from dataclasses import dataclass, field


def _suffix() -> str:
    return uuid.uuid4().hex[:10]


@dataclass
class User:
    username: str
    email: str
    password: str
    token: str = ""


@dataclass
class Article:
    title: str
    description: str
    body: str
    tags: list[str] = field(default_factory=list)


def new_user(password: str) -> User:
    s = _suffix()
    return User(username=f"qa_{s}", email=f"qa_{s}@example.com", password=password)


def new_article(tags: int = 2) -> Article:
    s = _suffix()
    return Article(
        title=f"Automation article {s}",
        description=f"About test automation {s}",
        body=f"Body written by an automated test, run {s}.",
        tags=[f"tag{s}{i}" for i in range(tags)],
    )
