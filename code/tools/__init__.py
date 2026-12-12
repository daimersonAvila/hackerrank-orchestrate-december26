"""Agent tools. Each tool is a plain function plus a Pydantic args model; registry() wires them."""
from agent import Tool, ToolRegistry

from .inspect_creative import CreativeInspection, InspectCreativeArgs, inspect_creative

INSPECT_CREATIVE = Tool(
    name="inspect_creative",
    description=("Look at an ad's copy, image(s) or video frames and answer a question about them. "
                 "Returns observations with citable references (video timestamps, image numbers, copy). "
                 "For videos pass timestamps_s or a window to inspect a specific moment."),
    args_model=InspectCreativeArgs,
    fn=inspect_creative,
)


def registry() -> ToolRegistry:
    return ToolRegistry([INSPECT_CREATIVE])


__all__ = ["CreativeInspection", "INSPECT_CREATIVE", "InspectCreativeArgs", "inspect_creative", "registry"]
