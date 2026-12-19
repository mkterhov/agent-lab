"""Radar settings, read from the environment.

The radar never hard-codes a model ID: it reads `LAB_MODEL` and `LAB_EFFORT` here and
passes them on as arguments. The harness takes all configuration as arguments, so reading
the environment belongs in the lab, not in `lab_harness`.

A missing or blank variable fails at startup with a message that names it, rather than
later as an obscure API error.
"""

from __future__ import annotations

import os
from collections.abc import Mapping
from dataclasses import dataclass


class SettingsError(ValueError):
    """A required setting is missing or empty."""


@dataclass(frozen=True)
class Settings:
    model: str
    effort: str

    @classmethod
    def from_env(cls, env: Mapping[str, str] | None = None) -> Settings:
        """Build settings from `env` (defaults to `os.environ`).

        Taking a mapping lets tests pass a plain dict instead of touching the real
        environment.
        """
        env = os.environ if env is None else env
        return cls(model=_required(env, "LAB_MODEL"), effort=_required(env, "LAB_EFFORT"))


def _required(env: Mapping[str, str], name: str) -> str:
    value = env.get(name, "").strip()
    if not value:
        raise SettingsError(f"{name} is not set; add it to .env (see .env.example)")
    return value
