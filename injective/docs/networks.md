# Networks and endpoints

Addresses come from the Injective docs. The chain IDs and versions were read from the public endpoints on 2026-12-13.

> Public endpoints are fine for development. Injective advises against them for high-traffic production; use a [hosted provider](https://docs.injective.network/infra/premium-endpoints) or your own node.

## At a glance

| | Mainnet | Testnet |
|---|---|---|
| Native chain ID | `injective-1` | `injective-888` |
| EVM chain ID | `1776` (`0x6f0`) | `1439` (`0x59f`) |
| Version running | v1.21.0-tracefix.2 | v1.21.1 |
| Gas token | INJ | INJ |

The native chain and the EVM are one network with two IDs. Mainnet's upgrade to [v1.21.1](https://docs.injective.network/infra/validator-mainnet/canonical-chain-upgrade-v1.21.1) is targeted for 17 December 2026; confirm on the [operator portal](https://chain.injective.network/upgrades).

## EVM

| | Mainnet | Testnet |
|---|---|---|
| JSON-RPC | `https://sentry.evm-rpc.injective.network/` | `https://k8s.testnet.json-rpc.injective.network/` |
| WebSocket | `wss://sentry.evm-ws.injective.network` | `wss://k8s.testnet.ws.injective.network/` |
| Archival JSON-RPC | `https://evm.archival.chain.virtual.json-rpc.injective.network/` | `https://testnet.evm.archival.chain.virtual.json-rpc.injective.network/` |
| Explorer | [Blockscout](https://blockscout.injective.network/) | [Blockscout](https://testnet.blockscout.injective.network/) |
| Explorer API | `https://blockscout-api.injective.network/api` | `https://testnet.blockscout-api.injective.network/api` |

## Native chain

| | Mainnet | Testnet |
|---|---|---|
| RPC | `https://sentry.tm.injective.network:443` | `https://testnet.sentry.tm.injective.network:443` |
| WebSocket | `wss://sentry.tm.injective.network:443/websocket` | `wss://testnet.sentry.tm.injective.network:443/websocket` |
| REST (LCD) | `https://sentry.lcd.injective.network:443` | `https://testnet.sentry.lcd.injective.network:443` |
| gRPC | `sentry.chain.grpc.injective.network:443` | `testnet.sentry.chain.grpc.injective.network:443` |
| gRPC-Web | `https://sentry.chain.grpc-web.injective.network:443` | `https://testnet.sentry.chain.grpc-web.injective.network:443` |
| Chain stream | `sentry.chain.stream.injective.network:443` | `testnet.sentry.chain.stream.injective.network:443` |
| Swagger | [Open](https://sentry.lcd.injective.network/swagger/) | [Open](https://testnet.sentry.lcd.injective.network/swagger/) |

## Indexer

| | Mainnet | Testnet |
|---|---|---|
| gRPC | `sentry.exchange.grpc.injective.network:443` | `testnet.sentry.exchange.grpc.injective.network:443` |
| gRPC-Web | `https://sentry.exchange.grpc-web.injective.network:443` | `https://testnet.sentry.exchange.grpc-web.injective.network:443` |
| Event provider | `k8s.global.mainnet.events.grpc.injective.network:443` | `eventprovider.grpc.testnet.injective.network:443` |
| Swagger | [Open](https://sentry.exchange.grpc-web.injective.network/swagger/) | [Open](https://testnet.sentry.exchange.grpc-web.injective.network/swagger/) |

## Token contracts

Check these against the [docs](https://docs.injective.network/developers-evm/network-information) before sending funds. The USDC, USDT and mainnet wINJ contracts returned the expected symbol.

| Token | Mainnet | Testnet |
|---|---|---|
| USDC | `0xa00C59fF5a080D2b954d0c75e46E22a0c371235a` | `0x0C382e685bbeeFE5d3d9C29e29E341fEE8E84C5d` |
| USDT | `0x88f7F2b685F9692caf8c478f5BADF09eE9B1Cc13` | `0xaDC7bcB5d8fe053Ef19b4E0C861c262Af6e0db60` |
| wINJ | `0x0000000088827d2d103ee2d9A6b781773AE03FfB` | `0x0000000088827d2d103ee2d9A6b781773AE03FfB` |
| wETH | `0x83A15000b753AC0EeE06D2Cb41a69e76D0D5c7F7` | Not listed |

CCTP contracts are on the [USDC page](https://docs.injective.network/developers-defi/usdc-stablecoin), and precompiles are in the [module map](modules.md#evm-precompiles).

## Tools

| | Mainnet | Testnet |
|---|---|---|
| Hub: staking and governance | [injhub.com](https://injhub.com/) | [Testnet Hub](https://testnet.hub.injective.network/) |
| Explorer | [InjScan](https://injscan.com/) | [Testnet explorer](https://testnet.explorer.injective.network/) |
| Operator portal | [Upgrades](https://chain.injective.network/upgrades), [snapshots](https://chain.injective.network/snapshots) | [Testnet portal](https://chain.injective.network/testnet) |
| Status | [Status page](https://uptime.com/statuspage/status.injective.network) | [Status page](https://uptime.com/statuspage/testnet.status.injective.network) |
| Free INJ | None | [Injective](https://testnet.faucet.injective.network/), [Google Cloud](https://cloud.google.com/application/web3/faucet/injective/testnet) |
| Free USDC | None | [Circle](https://faucet.circle.com/) |

Check the chain ID yourself:

```bash
curl -s https://sentry.evm-rpc.injective.network/ -H 'content-type: application/json' \
  -d '{"jsonrpc":"2.0","id":1,"method":"eth_chainId","params":[]}'
```
