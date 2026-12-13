#!/bin/sh

uv run ruff
uv run ty
uv run pytest
