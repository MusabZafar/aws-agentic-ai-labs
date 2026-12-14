import asyncio
from unittest.mock import AsyncMock

import pytest


def test_out_of_stock(lab, demo):
    result = asyncio.run(lab.check(demo, "B200"))
    assert result["steps"][0]["result"]["units"] == 0


@pytest.mark.parametrize("call", [("stock", {"sku": "?"}), ("unknown", {})])
def test_blocked(lab, demo, call):
    dispatch = AsyncMock()
    result = asyncio.run(lab.run_agent(demo, "lookup", lab.TOOLS, dispatch, call))
    dispatch.assert_not_awaited()
    assert result["steps"][0]["status"] == "error"


def test_limit(lab, demo):
    with pytest.raises(RuntimeError, match="limit"):
        asyncio.run(
            lab.run_agent(demo, "lookup", lab.TOOLS, lab.dispatch, ("stock", {}), max_calls=0)
        )
