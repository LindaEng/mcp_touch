from mcp.server.fastmcp import FastMCP

mcp = FastMCP("TouchDesigner Companion")


# ── MCP tools (callable by any MCP client) ──────────────────────


@mcp.tool()
def analyze_network(nodes_context: str) -> str:
    """Describe the nodes visible in the network screenshot, their connections, and overall structure."""
    return (
        f"Network analysis based on visible content:\n"
        f"{nodes_context}\n\n"
        "This describes the current node layout, data flow paths, "
        "and how components are interconnected."
    )


@mcp.tool()
def suggest_next_node(nodes_context: str, user_goal: str) -> str:
    """Given the current network state and the user's goal, recommend the next node to add and why."""
    return (
        f"Current network: {nodes_context}\n"
        f"User goal: {user_goal}\n\n"
        "Suggestion includes the recommended node type, where to place it "
        "in the network, wiring instructions, and reasoning based on the goal."
    )


@mcp.tool()
def diagnose_problem(visible_issues: str, problem_description: str) -> str:
    """Analyze the network for broken connections, missing inputs, wrong operator types, or data-flow issues."""
    return (
        f"Observed issues: {visible_issues}\n"
        f"Reported problem: {problem_description}\n\n"
        "Diagnosis identifies the root cause (e.g. missing connection, "
        "type mismatch, incorrect parameter) and a suggested fix."
    )


@mcp.tool()
def explain_node(node_name: str, node_context: str) -> str:
    """Explain what a specific node does and how it fits into the surrounding network."""
    return (
        f"Node: {node_name}\n"
        f"Context: {node_context}\n\n"
        "Explanation covers the node's purpose, its inputs/outputs, "
        "key parameters, and its role in the current network."
    )


# ── Anthropic tool definitions (for Claude function calling) ────

TOOL_DEFINITIONS = [
    {
        "name": "analyze_network",
        "description": "Describe the nodes visible in the network screenshot, their connections, and overall structure.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nodes_context": {
                    "type": "string",
                    "description": "Description of visible nodes, their types, positions, connections, and overall layout"
                }
            },
            "required": ["nodes_context"]
        }
    },
    {
        "name": "suggest_next_node",
        "description": "Given the current network state and the user's goal, recommend the next node to add and why.",
        "input_schema": {
            "type": "object",
            "properties": {
                "nodes_context": {
                    "type": "string",
                    "description": "Current state of the node network"
                },
                "user_goal": {
                    "type": "string",
                    "description": "What the user is trying to achieve"
                }
            },
            "required": ["nodes_context", "user_goal"]
        }
    },
    {
        "name": "diagnose_problem",
        "description": "Analyze the network for broken connections, missing inputs, wrong operator types, or data-flow issues.",
        "input_schema": {
            "type": "object",
            "properties": {
                "visible_issues": {
                    "type": "string",
                    "description": "What appears wrong in the network based on the screenshot (disconnected wires, red nodes, missing inputs, wrong types)"
                },
                "problem_description": {
                    "type": "string",
                    "description": "What the user reports is going wrong"
                }
            },
            "required": ["visible_issues", "problem_description"]
        }
    },
    {
        "name": "explain_node",
        "description": "Explain what a specific node does and how it fits into the surrounding network.",
        "input_schema": {
            "type": "object",
            "properties": {
                "node_name": {
                    "type": "string",
                    "description": "Name or label of the node to explain"
                },
                "node_context": {
                    "type": "string",
                    "description": "What nodes surround it and how it's connected"
                }
            },
            "required": ["node_name", "node_context"]
        }
    }
]


# ── Tool implementation map (name → function) ───────────────────

TOOL_IMPLEMENTATIONS = {
    "analyze_network": analyze_network,
    "suggest_next_node": suggest_next_node,
    "diagnose_problem": diagnose_problem,
    "explain_node": explain_node,
}
