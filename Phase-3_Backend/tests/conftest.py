"""Shared pytest fixtures and configuration."""

from __future__ import annotations

from datetime import UTC, datetime

import pytest

from app.core.clock import FrozenClock
from app.core.config import reset_settings_cache
from app.core.ids import SequentialIdProvider


@pytest.fixture(autouse=True)
def clean_settings_cache() -> None:
    """Clear settings cache around every test."""
    reset_settings_cache()


@pytest.fixture
def frozen_clock() -> FrozenClock:
    return FrozenClock(datetime(2025, 1, 1, 12, 0, 0, tzinfo=UTC))


@pytest.fixture
def seq_ids() -> SequentialIdProvider:
    return SequentialIdProvider()
