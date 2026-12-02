# mcp-web3-agent-starter

Lightweight Model Context Protocol (MCP) JSON-RPC 2.0 server and EVM Web3 inspection CLI in pure Python.

## Features
- **MCP Stdio Server (`--stdio`)**: Implements `initialize`, `tools/list`, and `tools/call` over JSON-RPC 2.0 for MCP-compatible clients.
- **Live EVM JSON-RPC Tools**:
  - `get_wallet_balance`: Queries `eth_getBalance` via public or custom `WEB3_RPC_URL`.
  - `get_network_metrics`: Queries `eth_blockNumber` and `eth_gasPrice` in Gwei.
- **Zero External Dependencies**: Uses Python standard library only.

## Quick Start

### CLI Mode
```bash
git clone https://github.com/Darkshanu/mcp-web3-agent-starter.git
cd mcp-web3-agent-starter
python agent.py --address 0xd8dA6BF26964aF9D7eEd9e03E53415D37aA96045
```

### MCP Stdio Server Mode
```bash
python agent.py --stdio
```

Optional custom RPC endpoint:
```bash
export WEB3_RPC_URL="https://ethereum-rpc.publicnode.com"
```

## License
MIT License — see [LICENSE](LICENSE).
