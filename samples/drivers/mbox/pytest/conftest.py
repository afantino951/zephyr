# SPDX-FileCopyrightText: Copyright The Zephyr Project Contributors
# SPDX-License-Identifier: Apache-2.0

import argparse

import pytest


def _nonnegative_int(value: str) -> int:
    try:
        channel = int(value)
    except ValueError as exc:
        raise argparse.ArgumentTypeError("channel must be a nonnegative integer") from exc

    if channel < 0:
        raise argparse.ArgumentTypeError("channel must be a nonnegative integer")

    return channel


def pytest_addoption(parser: pytest.Parser) -> None:
    parser.addoption(
        "--ping-channel",
        type=_nonnegative_int,
        default=None,
        help="Expected HOST Ping mailbox channel ID (default: any numeric ID)",
    )
    parser.addoption(
        "--pong-channel",
        type=_nonnegative_int,
        default=None,
        help="Expected HOST Pong mailbox channel ID (default: any numeric ID)",
    )
