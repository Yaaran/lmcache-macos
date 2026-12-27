# SPDX-License-Identifier: Apache-2.0
"""Failure handling of the nixl transfer channel client, without a nixl runtime."""

# Standard
from unittest.mock import MagicMock
import threading

# Third Party
import pytest

nixl_impl = pytest.importorskip(
    "lmcache.v1.distributed.transfer_channel.impl.nixl_impl"
)


def _client_with_task(agent: MagicMock):
    client = object.__new__(nixl_impl.NixlTransferChannelClient)
    client._lock = threading.Lock()
    client._ctx = MagicMock(agent=agent)
    client._tasks = {7: (MagicMock(), [MagicMock(), MagicMock()])}
    return client


def test_query_status_reports_a_raising_transfer_as_failed():
    """The bindings raise when a transfer failed (the peer died); the task
    must end as failed instead of raising on every poll."""
    agent = MagicMock()
    agent.check_xfer_state.side_effect = RuntimeError("NIXL_ERR_REMOTE_DISCONNECT")
    client = _client_with_task(agent)

    result = client.query_status(7)

    assert result.is_finished()
    assert result.succeeded_mask == [False, False]
    agent.release_xfer_handle.assert_called_once()
    with pytest.raises(KeyError):
        client.query_status(7)
