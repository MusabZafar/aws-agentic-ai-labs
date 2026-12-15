import asyncio


def test_real_mcp_exchange(lab, demo):
    response = asyncio.run(lab.lookup(demo, "ORD-17"))
    assert "delivery_status" in response["discovered"]
    assert response["steps"][0]["status"] == "success"
    assert "delivered" in response["answer"]
