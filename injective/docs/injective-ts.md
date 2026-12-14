# injective-ts: source map

[InjectiveLabs/injective-ts](https://github.com/InjectiveLabs/injective-ts) is the TypeScript monorepo behind most Injective front ends and bots. Apache-2.0, default branch `master`. Checked 2026-12-13 at release [v1.21.6](https://github.com/InjectiveLabs/injective-ts/releases/tag/v1.21.6); all packages share that version.

```bash
pnpm add @injectivelabs/sdk-ts @injectivelabs/networks @injectivelabs/utils
```

## Read before upgrading to v1.21

The [sdk-ts README](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/README.md) lists these changes. The docs site does not reflect all of them.

- **Decimal scaling changed.** `toProto()` on `MsgUpdateSpotMarketV2`, `MsgUpdateDerivativeMarketV2` and `MsgInstantSpotMarketLaunchV2` now takes human-readable decimals. If you still pass pre-scaled values, they go out 10^18 times too large.
- **Older SDKs can't sign some messages.** Exchange V2 messages signed by Ledger, Amino or EIP-712 v1 need this SDK version on a v1.21 chain. EIP-712 v2 and direct signing are unaffected.
- **Some messages reject EIP-712 v1.** `getEip712TypedData()` throws for them; use `broadcastV2()` or `getEip712TypedDataV2()`.
- **Removed:** binary-options message builders, `MsgRewardsOptOut`, `ChainGrpcWasmXApi`, and exchange queries for trading rewards, binary-options markets and historical trade records.
- **Retired oracle sources:** market-launch proposals and insurance funds reject Coinbase, PriceFeed and Stork.

Coming from before v1.17.2? Follow the [migration guide](https://github.com/InjectiveLabs/injective-ts/blob/master/docs/MIGRATION.md): `setMetadata()` is async, wallets must be loaded with `setWallet()`, and the `Buffer` and Apollo dependencies are gone.

## Packages

| Package | What it does |
|---|---|
| [sdk-ts](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts) | Main SDK: queries, streams, messages, accounts, signing and broadcasting |
| [networks](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/networks) | Endpoint and chain-ID presets for each network |
| [utils](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/utils) | Number, formatting, HTTP and time helpers |
| [ts-types](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/ts-types) | Shared types, chain IDs and message type URLs |
| [exceptions](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/exceptions) | Shared error classes |
| [wallets](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets) | 14 wallet packages, listed [below](#wallets) |

## Find it in `sdk-ts`

Import from subpaths rather than the root; the migration guide puts the saving at 10–30% of bundle size.

| You want to | Import from `@injectivelabs/sdk-ts` | Source |
|---|---|---|
| Query chain state | `/client/chain` | [client/chain/grpc](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/chain/grpc), [rest](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/chain/rest) |
| Query markets, orders and history | `/client/indexer` | [client/indexer/grpc](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/indexer/grpc), [rest](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/indexer/rest) |
| Stream live market data | `/client/indexer` | [client/indexer/grpc_stream](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/indexer/grpc_stream) |
| Stream RFQ quotes as maker or taker | `/client/indexer` | [client/indexer/ws](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/indexer/ws) |
| Query name service, swap and Neptune contracts | `/client/wasm` | [client/wasm](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/wasm) |
| Read liquidity-program data | `/client/olp` | [client/olp](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/olp) |
| Read points and referral data | `/client/abacus`, `/client/tcAbacus` | [abacus](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/abacus), [tcAbacus](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/client/tcAbacus) |
| Build messages | `/core/modules` | [core/modules](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/modules) |
| Create, sign and broadcast | `/core/tx` | [core/tx](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/tx), [README](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/core/tx/README.md) |
| Handle keys and addresses | `/core/accounts` | [core/accounts](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/accounts) |
| Use CosmJS-style clients | `/cosmjs` | [core/stargate](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/stargate) |

Files worth opening first:

- [MsgBroadcasterWithPk.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/core/tx/broadcaster/MsgBroadcasterWithPk.ts): one-call broadcasting with a private key, for bots and scripts.
- [IndexerGrpcDerivativesApi.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/client/indexer/grpc/IndexerGrpcDerivativesApi.ts) and [IndexerGrpcSpotApi.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/client/indexer/grpc/IndexerGrpcSpotApi.ts): market data.
- [ChainGrpcExchangeApi.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/client/chain/grpc/ChainGrpcExchangeApi.ts): exchange state straight from the chain.
- [exchange/msgs](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/modules/exchange/msgs): every order, margin and market message. The `V2` files match the exchange v2 API.
- [eip712.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/sdk-ts/src/core/tx/eip712/eip712.ts): typed data for Ethereum wallets.

## Networks

[endpoints.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/networks/src/endpoints.ts) holds the URLs. Use `Network.MainnetSentry` or `Network.TestnetSentry`.

> **EVM chain ID:** `getNetworkInfo().evmChainId` returns `1` on mainnet and `11155111` on testnet. Those are Ethereum and Sepolia. For Injective's own EVM use `EvmChainId.MainnetEvm` (1776) or `EvmChainId.TestnetEvm` (1439) from [types.ts](https://github.com/InjectiveLabs/injective-ts/blob/master/packages/ts-types/src/types.ts).

## Wallets

Most apps need only `wallet-strategy`, which loads the rest on demand. Use a single-wallet package with `wallet-core` for a smaller build.

| Package | Covers |
|---|---|
| [wallet-strategy](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-strategy) | All wallets behind one interface |
| [wallet-core](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-core) | The strategy engine and `MsgBroadcaster` |
| [wallet-base](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-base) | Shared types, including the `Wallet` list |
| [wallet-evm](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-evm) | EVM browser wallets such as MetaMask |
| [wallet-cosmos](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-cosmos) | Cosmos browser wallets such as Keplr |
| [wallet-cosmos-strategy](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-cosmos-strategy) | Cosmos wallets only, behind one interface |
| [wallet-cosmostation](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-cosmostation) | Cosmostation |
| [wallet-wallet-connect](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-wallet-connect) | WalletConnect |
| [wallet-ledger](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-ledger) | Ledger |
| [wallet-trezor](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-trezor) | Trezor |
| [wallet-magic](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-magic) | Magic (email and social login) |
| [wallet-privy](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-privy) | Privy embedded wallets |
| [wallet-turnkey](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-turnkey) | Turnkey embedded wallets |
| [wallet-private-key](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/wallets/wallet-private-key) | Raw private key |

The older `@injectivelabs/wallet-ts` package stopped at 1.14.41 on npm, although the migration guide still imports it.

## Docs and examples

| Resource | Use it for |
|---|---|
| [injective-ts-examples](https://github.com/InjectiveLabs/injective-ts-examples) | Runnable Node.js scripts |
| [Transactions](https://docs.injective.network/developers-native/transactions) | Signing flows by wallet type |
| [Transaction examples](https://docs.injective.network/developers-native/examples) | One page of message code per module |
| [Chain queries](https://docs.injective.network/developers-native/query-chain) | Query code per module |
| [Indexer queries](https://docs.injective.network/developers-native/query-indexer) and [streams](https://docs.injective.network/developers-native/query-indexer-stream) | Market data code |
| [Wallet strategy](https://docs.injective.network/developers-native/wallets/strategy) | Connecting wallets |
| [CANCELLATION.md](https://github.com/InjectiveLabs/injective-ts/blob/master/docs/CANCELLATION.md) | Cancelling requests and streams with `AbortSignal` |
| [protoV2](https://github.com/InjectiveLabs/injective-ts/tree/master/protoV2) | How the protobuf types are generated |

`docs.ts.injective.network`, which the README links, now redirects to the main docs site. The README's API Reference link returns 404.
