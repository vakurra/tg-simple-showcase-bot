import re
from pathlib import Path

from fluent.runtime import FluentLocalization, FluentResourceLoader

from constants import emoji
from aiogram.types import RichTextCustomEmoji


class TextService:
    def __init__(self, locale: str = "ru") -> None:
        locales = Path(__file__).parent.parent / "locales"
        loader = FluentResourceLoader(str(locales))

        self._fluent = FluentLocalization(
            locales=[locale],
            resource_ids=[f"{locale}.ftl"],
            resource_loader=loader,
        )

        self._emoji = {
            name.lower(): value
            for name, value in vars(emoji).items()
            if isinstance(value, emoji.Emoji)
        }

    def __call__(self, key: str, **kwargs) -> str:
        """Обычный текст с HTML emoji."""

        variables = {
            **kwargs,
            **{
                name: value.html()
                for name, value in self._emoji.items()
            },
        }

        return self._fluent.format_value(key, variables)

    def rich(self, key: str, **kwargs):
        variables = {
            **kwargs,
            **{
                name: f"__EMOJI_{name}__"
                for name in self._emoji
            },
        }

        raw = self._fluent.format_value(key, variables)
        result = []
        pattern = r"__EMOJI_(\w+)__"
        parts = re.split(pattern, raw)

        for part in parts:
            if part in self._emoji:
                result.append(self._emoji[part].rich())
            elif part:
                result.append(part)

        return result
        