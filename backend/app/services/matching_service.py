"""Match Reddit content against campaign keywords (and optional negative keywords)."""

import re
from typing import List


class MatchingService:
    """Keyword-based matching for posts and comments."""

    @staticmethod
    def normalize(text: str) -> str:
        """Lowercase and collapse whitespace for matching."""
        if not text:
            return ""
        return " ".join(re.split(r"\s+", text.lower().strip()))

    @staticmethod
    def matches_keywords(text: str, keywords: List[str]) -> tuple[bool, str | None]:
        """
        Return (matched, match_reason).
        match_reason is the first keyword that matched, or None.
        """
        if not keywords:
            return False, None
        normalized = MatchingService.normalize(text)
        for kw in keywords:
            if not kw or not kw.strip():
                continue
            # Simple substring; could use regex for whole-word if needed
            if kw.lower().strip() in normalized:
                return True, kw
        return False, None

    @staticmethod
    def matches_negative_keywords(text: str, negative_keywords: List[str]) -> bool:
        """Return True if any negative keyword appears (should exclude lead)."""
        if not negative_keywords:
            return False
        normalized = MatchingService.normalize(text)
        for kw in negative_keywords:
            if not kw or not kw.strip():
                continue
            if kw.lower().strip() in normalized:
                return True
        return False

    @classmethod
    def should_create_lead(
        cls,
        text: str,
        keywords: List[str],
        negative_keywords: List[str],
    ) -> tuple[bool, str | None]:
        """
        Returns (should_create_lead, match_reason).
        Lead is created only if at least one keyword matches and no negative keyword matches.
        """
        if cls.matches_negative_keywords(text, negative_keywords):
            return False, None
        return cls.matches_keywords(text, keywords)
