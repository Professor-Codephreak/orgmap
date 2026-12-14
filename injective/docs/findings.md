# Problems found in the official resources

Found while building this map, 2026-12-13. Each was checked against the live page, repo or network.

## Could cost you time or money

| Problem | What to do |
|---|---|
| The [DeFi Integration](https://docs.injective.network/developers-defi/defi-integration) page gives the Exchange precompile address as `0x68`. That is the Swap precompile; Exchange is `0x65`. | Use the [precompile table](modules.md#evm-precompiles). |
| `injective-ts` v1.21 changed decimal scaling for three market messages. Old code sends values 10^18 times too large. | Read the [upgrade notes](injective-ts.md#read-before-upgrading-to-v121). |
| `getNetworkInfo().evmChainId` in `injective-ts` returns Ethereum's IDs, not Injective's. | Use `EvmChainId.MainnetEvm` or `TestnetEvm`. |
| The [MCP server](https://docs.injective.network/developers-ai/mcp) sample config points at mainnet, and the server can trade. | Set `INJECTIVE_NETWORK` to testnet first. |

## Source code is no longer fully public

- [`injective-core`](https://github.com/InjectiveFoundation/injective-core) `master` and its newest tag contain only a file named `SOURCE_CODE_IS_PRIVATE`. The commit message says source is private from 9 September 2026.
- The newest mainline source still public is the [`release/v1.20.x`](https://github.com/InjectiveFoundation/injective-core/tree/release/v1.20.x) branch. Nothing is public for v1.21.
- The repos behind two npm packages the docs recommend, `@injectivelabs/ainj` and `@injectivelabs/x402`, are not public.

## Docs that are out of date

| Where | Problem |
|---|---|
| [Oracle Precompile](https://docs.injective.network/developers-evm/oracle-precompile) | Says the precompile is "not yet available". It answers at `0x67` on both networks, and returned an INJ/USD price on mainnet. |
| [Precompiles](https://docs.injective.network/developers-evm/precompiles) | The address table leaves out Oracle (`0x67`). |
| [Testnet](https://docs.injective.network/testnet) | Names v1.21.0-beta.2 as the latest binary. Testnet runs v1.21.1. |
| [WasmX queries](https://docs.injective.network/developers-native/query-chain/wasmx) | Uses `ChainGrpcWasmXApi`, which the v1.21 SDK removed. |
| [Exchange messages](https://docs.injective.network/developers-native/examples/exchange) | Shows `MsgRewardsOptOut`, which the v1.21 SDK removed. |
| [Upgrade to 10009](https://docs.injective.network/infra/validator-mainnet/canonical-chain-upgrade-10009) | Dated January 2022, but its binaries were built in January 2023. |

## Gaps and broken links

- [`llms.txt`](https://docs.injective.network/llms.txt), the index meant for AI tools, misses 49 of the 418 pages. They include x402, the AI SDK, USDC and v1.21 upgrades. They're marked † in the [docs map](docs-map.md).
- **Empty pages:** eight published pages contain only "(WIP)": [DeFi FAQ](https://docs.injective.network/defi/faq), [Queries](https://docs.injective.network/defi/queries), [Get INJ](https://docs.injective.network/defi/tokens/get-inj), [Liquidity provision](https://docs.injective.network/developers-defi/liquidity-provision), [Infra FAQ](https://docs.injective.network/infra/faq), [Networks](https://docs.injective.network/infra/networks), and node access with [Python](https://docs.injective.network/infra/interact-node-python) and [TypeScript](https://docs.injective.network/infra/interact-node-typescript).
- **Unfilled template:** [this upgrade page](https://docs.injective.network/infra/validator-mainnet/canonical-chain-upgrade-X.Y.Z) is published with its `$VERSION` placeholders showing.
- **SDK docs:** the API Reference link in the `sdk-ts` README returns 404. The [migration guide](https://github.com/InjectiveLabs/injective-ts/blob/master/docs/MIGRATION.md) imports `@injectivelabs/sdk-ts/networks`, which the package does not export; use `@injectivelabs/networks`.
- **wETH metadata:** the mainnet wETH contract returns an empty name and symbol, so wallets may show it unlabelled.

## Not checked

- Code samples were read, not run.
- Solution-page claims about volume, cost, partners and custody were not verified.
- Older upgrade pages were indexed by date, proposal and height, not studied.
