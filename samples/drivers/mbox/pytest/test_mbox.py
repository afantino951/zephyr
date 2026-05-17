# SPDX-FileCopyrightText: Copyright The Zephyr Project Contributors
# SPDX-License-Identifier: Apache-2.0

import re
import time

import pytest
from twister_harness import DeviceAdapter

TIMEOUT = 10
_EVENT_PATTERN = re.compile(r"(Ping|Pong) \(on channel (\d+)\)")


def _verify_connection(
    dut: DeviceAdapter,
    connection_index: int,
    core: str,
    expected_channels: dict[str, int | None],
) -> None:
    deadline = time.monotonic() + TIMEOUT
    lines: list[str] = []
    events: set[str] = set()
    banner = f"Hello from {core} -"
    banner_seen = False

    while not banner_seen or events != {"Ping", "Pong"}:
        remaining = deadline - time.monotonic()
        if remaining <= 0:
            pytest.fail(f"Timed out waiting for {core} output on UART {connection_index}: {lines}")

        try:
            lines.extend(
                dut.readlines_until(
                    connection_index=connection_index,
                    num_of_lines=1,
                    timeout=remaining,
                    print_output=True,
                )
            )
        except AssertionError as exc:
            pytest.fail(
                f"Timed out waiting for {core} output on UART {connection_index}: {lines}. {exc}"
            )

        banner_seen = banner_seen or banner in lines[-1]
        event = _EVENT_PATTERN.search(lines[-1])
        if event is not None:
            event_name = event.group(1)
            channel = int(event.group(2))
            expected_channel = expected_channels.get(event_name)
            if expected_channel is not None:
                assert channel == expected_channel, (
                    f"HOST {event_name} used channel {channel}, expected {expected_channel}"
                )
            events.add(event_name)


def test_host_uart(dut: DeviceAdapter, request: pytest.FixtureRequest) -> None:
    """Verify the host banner and mailbox events on the host UART."""
    _verify_connection(
        dut,
        0,
        "HOST",
        {
            "Ping": request.config.getoption("--ping-channel"),
            "Pong": request.config.getoption("--pong-channel"),
        },
    )


def test_remote_uart(dut: DeviceAdapter) -> None:
    """Verify the remote banner and mailbox events when a remote UART exists."""
    if len(dut.connections) < 2:
        pytest.skip("No remote UART connection configured for this device")

    _verify_connection(dut, 1, "REMOTE", {})
