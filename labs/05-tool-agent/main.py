"""Use Converse tool calls to answer an inventory question."""

import asyncio

from labkit.cli import run
from labkit.model import Model, parser, show
from labkit.tools import run_agent, tool

INVENTORY = {"A100": 12, "B200": 0, "C300": 7}
TOOLS = [
    tool(
        "stock",
        "Look up units available by product SKU.",
        {
            "type": "object",
            "properties": {"sku": {"type": "string", "pattern": "^[A-Z][0-9]{3}$"}},
            "required": ["sku"],
            "additionalProperties": False,
        },
    )
]


async def dispatch(name, args):
    if name != "stock" or args["sku"] not in INVENTORY:
        raise ValueError("Unknown inventory item")
    return {"sku": args["sku"], "units": INVENTORY[args["sku"]]}


async def check(model, sku):
    return await run_agent(
        model,
        f"How many units of {sku} are available? Check stock.",
        TOOLS,
        dispatch,
        ("stock", {"sku": sku}),
    )


def main() -> None:
    cli = parser(__doc__)
    cli.add_argument("--sku", default="A100")
    args = cli.parse_args()
    model = Model(args.live)
    show({"mode": model.mode, **asyncio.run(check(model, args.sku))})


if __name__ == "__main__":
    run(main)
