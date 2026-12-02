import argparse
import json
import os
import sys
import urllib.request
from typing import Any, Dict, List, Optional


DEFAULT_RPC_URL = os.environ.get("WEB3_RPC_URL", "https://ethereum-rpc.publicnode.com")


def rpc_call(method: str, params: List[Any], rpc_url: str = DEFAULT_RPC_URL) -> Any:
    payload = json.dumps({
        "jsonrpc": "2.0",
        "id": 1,
        "method": method,
        "params": params,
    }).encode("utf-8")
    req = urllib.request.Request(
        rpc_url,
        data=payload,
        headers={"Content-Type": "application/json", "User-Agent": "mcp-web3-agent-starter/1.0"},
        method="POST",
    )
    with urllib.request.urlopen(req, timeout=12) as resp:
        data = json.loads(resp.read().decode("utf-8"))
    if "error" in data:
        raise RuntimeError(data["error"].get("message", "RPC error"))
    return data.get("result")


def get_wallet_balance(address: str, rpc_url: str = DEFAULT_RPC_URL) -> Dict[str, Any]:
    if not address.startswith("0x") or len(address) != 42:
        raise ValueError("Invalid EVM wallet address format (expected 0x + 40 hex chars).")
    wei_hex = rpc_call("eth_getBalance", [address, "latest"], rpc_url=rpc_url)
    wei = int(wei_hex, 16)
    eth = wei / 10**18
    return {
        "address": address,
        "balance_wei": str(wei),
        "balance_eth": round(eth, 6),
        "rpc_url": rpc_url,
    }


def get_network_metrics(rpc_url: str = DEFAULT_RPC_URL) -> Dict[str, Any]:
    block_hex = rpc_call("eth_blockNumber", [], rpc_url=rpc_url)
    gas_hex = rpc_call("eth_gasPrice", [], rpc_url=rpc_url)
    return {
        "latest_block": int(block_hex, 16),
        "gas_price_gwei": round(int(gas_hex, 16) / 10**9, 3),
        "rpc_url": rpc_url,
    }


TOOLS_SCHEMA = [
    {
        "name": "get_wallet_balance",
        "description": "Fetch live native ETH balance for an EVM wallet address via JSON-RPC.",
        "inputSchema": {
            "type": "object",
            "properties": {
                "address": {"type": "string", "description": "EVM wallet address (0x...)"},
            },
            "required": ["address"],
        },
    },
    {
        "name": "get_network_metrics",
        "description": "Fetch latest EVM block number and current gas price in Gwei.",
        "inputSchema": {
            "type": "object",
            "properties": {},
        },
    },
]


def handle_mcp_request(msg: Dict[str, Any]) -> Optional[Dict[str, Any]]:
    req_id = msg.get("id")
    method = msg.get("method", "")
    params = msg.get("params") or {}

    if method == "notifications/initialized":
        return None

    if method == "initialize":
        return {
            "jsonrpc": "2.0",
            "id": req_id,
            "result": {
                "protocolVersion": "2024-11-05",
                "capabilities": {"tools": {}},
                "serverInfo": {"name": "mcp-web3-agent-starter", "version": "1.0.0"},
            },
        }

    if method == "tools/list":
        return {"jsonrpc": "2.0", "id": req_id, "result": {"tools": TOOLS_SCHEMA}}

    if method == "tools/call":
        name = params.get("name")
        arguments = params.get("arguments") or {}
        try:
            if name == "get_wallet_balance":
                output = get_wallet_balance(str(arguments.get("address", "")))
            elif name == "get_network_metrics":
                output = get_network_metrics()
            else:
                raise ValueError(f"Unknown tool: {name}")
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {"content": [{"type": "text", "text": json.dumps(output, indent=2)}]},
            }
        except Exception as exc:
            return {
                "jsonrpc": "2.0",
                "id": req_id,
                "result": {
                    "isError": True,
                    "content": [{"type": "text", "text": f"Error: {exc}"}],
                },
            }

    return {
        "jsonrpc": "2.0",
        "id": req_id,
        "error": {"code": -32601, "message": f"Method not found: {method}"},
    }


def serve_stdio() -> None:
    for raw_line in sys.stdin:
        line = raw_line.strip()
        if not line:
            continue
        try:
            msg = json.loads(line)
        except json.JSONDecodeError:
            continue
        response = handle_mcp_request(msg)
        if response is not None:
            sys.stdout.write(json.dumps(response) + "\n")
            sys.stdout.flush()


def main():
    parser = argparse.ArgumentParser(description="MCP Web3 Agent Starter (JSON-RPC + EVM)")
    parser.add_argument("--stdio", action="store_true", help="Run as an MCP stdio server")
    parser.add_argument(
        "--address",
        default="0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045",
        help="EVM address to inspect in CLI mode",
    )
    args = parser.parse_args()

    if args.stdio:
        serve_stdio()
        return

    metrics = get_network_metrics()
    balance = get_wallet_balance(args.address)
    print(json.dumps({"network": metrics, "wallet": balance}, indent=2))


if __name__ == "__main__":
    main()
