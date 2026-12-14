# Injective source map

Public repositories by what you'd use them for. "Updated" is the last push as of 2026-12-13. All 212 repos, including 91 forks, are in [`data/repos.json`](../data/repos.json).

- [SDKs](#sdks)
- [Solidity](#solidity)
- [CosmWasm](#cosmwasm)
- [AI and agents](#ai-and-agents)
- [Templates and examples](#templates-and-examples)
- [Trading apps and bots](#trading-apps-and-bots)
- [Chain, nodes and indexers](#chain-nodes-and-indexers)
- [Token and protocol data](#token-and-protocol-data)
- [Archived or superseded](#archived-or-superseded)

## SDKs

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [injective-ts](https://github.com/InjectiveLabs/injective-ts) | TypeScript apps, wallets and bots. [Detailed map](injective-ts.md) | Apache-2.0 | 2026-12-09 |
| [sdk-go](https://github.com/InjectiveLabs/sdk-go) | Go services. Also has the public module types. | Apache-2.0 | 2026-12-07 |
| [sdk-python](https://github.com/InjectiveLabs/sdk-python) | Python bots and analysis | Apache-2.0 | 2026-11-25 |
| [injective-rust](https://github.com/InjectiveLabs/injective-rust) | Rust bindings; `injective-std` is the current CosmWasm choice | Not stated | 2026-06-15 |

Where to look inside:

- **Go:** [chain client](https://github.com/InjectiveLabs/sdk-go/tree/master/client/chain), [indexer client](https://github.com/InjectiveLabs/sdk-go/tree/master/client/exchange), [chain examples](https://github.com/InjectiveLabs/sdk-go/tree/master/examples/chain), [indexer examples](https://github.com/InjectiveLabs/sdk-go/tree/master/examples/exchange), [protobuf](https://github.com/InjectiveLabs/sdk-go/tree/master/proto/injective)
- **Python:** [pyinjective](https://github.com/InjectiveLabs/sdk-python/tree/master/pyinjective), [chain examples](https://github.com/InjectiveLabs/sdk-python/tree/master/examples/chain_client), [indexer examples](https://github.com/InjectiveLabs/sdk-python/tree/master/examples/exchange_client)

## Solidity

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [solidity-contracts](https://github.com/InjectiveLabs/solidity-contracts) | Precompile interfaces and MTS token templates | Apache-2.0 text | 2026-12-04 |
| [foundry](https://github.com/InjectiveLabs/foundry/tree/v1.4.x-inj) | Foundry fork that knows Injective's precompiles | Fork | 2026-01-08 |
| [stablecoin-evm](https://github.com/InjectiveLabs/stablecoin-evm/tree/fiattoken-inj) | Circle's USDC contracts adapted for Injective | Fork | 2025-10-31 |

Key contracts in `solidity-contracts`:

- [BankERC20.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/BankERC20.sol): base for any MTS token
- [MintBurnBankERC20.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/MintBurnBankERC20.sol): the owner can mint and burn
- [FixedSupplyBankERC20.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/FixedSupplyBankERC20.sol): no owner, fixed supply
- [PermissionsHook.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/PermissionsHook.sol): base for compliance hooks
- [WINJ9.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/WINJ9.sol): wrapped INJ
- [InjectivePyth.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/InjectivePyth.sol) and [InjectiveAggregatorV3.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/InjectiveAggregatorV3.sol): serve Injective oracle prices through Pyth and Chainlink interfaces
- [demos](https://github.com/InjectiveLabs/solidity-contracts/tree/master/demos): one per precompile, plus a local network

Precompile addresses are in the [module map](modules.md#evm-precompiles).

## CosmWasm

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [injective-std](https://github.com/InjectiveLabs/injective-rust/tree/dev/packages/injective-std) | Call Injective modules from contracts with `Any` messages | Not stated | 2026-06-15 |
| [test-tube](https://github.com/InjectiveLabs/test-tube) | Test contracts against real chain logic | Apache-2.0 | 2026-06-15 |
| [cw-injective](https://github.com/InjectiveLabs/cw-injective) | Example contracts and [injective-math](https://github.com/InjectiveLabs/cw-injective/tree/dev/packages/injective-math). Its `injective-cosmwasm` package is no longer maintained. | Apache-2.0 | 2026-06-15 |
| [swap-contract](https://github.com/InjectiveLabs/swap-contract) | Token swaps using atomic orders | GPL-style; read the file | 2026-08-03 |
| [cw20-adapter](https://github.com/InjectiveLabs/cw20-adapter) | Convert existing CW20 tokens to native denoms | GPL-style; read the file | 2026-08-23 |
| [cw-counter](https://github.com/InjectiveLabs/cw-counter) | The contract used in the docs tutorial | Apache-2.0 | 2022-12-28 |

## AI and agents

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [agent-skills](https://github.com/InjectiveLabs/agent-skills) | 21 skills for Claude Code, Codex and similar tools | Apache-2.0 | 2026-07-11 |
| [mcp-server](https://github.com/InjectiveLabs/mcp-server) | Let an AI assistant query and trade | Not stated | 2026-07-14 |
| [injective-agent-sdk](https://github.com/InjectiveLabs/injective-agent-sdk) | Register ERC-8004 agent identities | Not stated | 2026-04-28 |
| [iAgent](https://github.com/InjectiveLabs/iAgent) | Earlier OpenAI-based trading agent | Not stated | 2025-03-25 |

## Templates and examples

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [inj-examples](https://github.com/InjectiveLabs/inj-examples) | **Best starting point.** Foundry, Hardhat and React templates, plus demos | MIT | 2026-11-24 |
| [injective-ts-examples](https://github.com/InjectiveLabs/injective-ts-examples) | Runnable TypeScript scripts | MIT | 2026-06-27 |
| [injective-dev](https://github.com/injective-dev) | Standalone templates, including [Vue](https://github.com/injective-dev/vue-injective-template), and workshop code | Varies | 2026-07-03 |
| [Ninja-Labs-Devs](https://github.com/Ninja-Labs-Devs) | Mirrors of those templates, linked from `/dev` | Varies | 2026-07-28 |
| [injective-simple-sc-counter-ui](https://github.com/InjectiveLabs/injective-simple-sc-counter-ui) | Counter dApp used in the docs | Not stated | 2023-04-05 |

Demos in `inj-examples`: [precompiles](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/precompiles), [swaps](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/swap-precompile), [IBC](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/ibc-precompile), [USDC](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/usdc), [LayerZero OFT](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/layerzero-oft) and [ACME Bridge](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/acme-bridge).

## Trading apps and bots

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [pdaas](https://github.com/InjectiveLabs/pdaas) | Launch a branded perps DEX (Vue) | Apache-2.0 | 2026-05-13 |
| [injective-helix-demo](https://github.com/InjectiveLabs/injective-helix-demo) | Study a full exchange front end (Vue) | Apache-2.0 | 2026-05-13 |
| [injective-ui](https://github.com/InjectiveLabs/injective-ui) | UI layer shared by Injective's apps | MIT | 2026-12-10 |
| [injective-trader](https://github.com/InjectiveLabs/injective-trader) | Write and run trading strategies in Python | Apache-2.0 | 2025-11-19 |
| [injective-rfq-toolkit](https://github.com/InjectiveLabs/injective-rfq-toolkit) | Connect a market maker to RFQ (Python, TypeScript, Go) | Apache-2.0 | 2026-11-26 |
| [injective-liquidator-bot](https://github.com/InjectiveLabs/injective-liquidator-bot) | Example liquidation bot in Go | Apache-2.0 | 2024-09-20 |

## Chain, nodes and indexers

| Repo | Use it for | License | Updated |
|---|---|---|---|
| [injective-core](https://github.com/InjectiveFoundation/injective-core/releases) | Official binaries only. Public source stops at v1.20.x; see the [module map](modules.md). | BSL 1.1 | 2026-12-08 |
| [evm-gateway](https://github.com/InjectiveLabs/evm-gateway) | Production Ethereum JSON-RPC server | BSL 1.1 | 2026-12-04 |
| [injective-indexer-releases](https://github.com/InjectiveLabs/injective-indexer-releases) | Docker setup for your own indexer | Not stated | 2026-11-19 |
| [stitch](https://github.com/InjectiveLabs/stitch) | Route requests across a fleet of nodes | MIT | 2026-12-01 |
| [coremon](https://github.com/InjectiveLabs/coremon) | Monitor a chain in detail | Not stated | 2026-11-24 |
| [chain-stresser](https://github.com/InjectiveLabs/chain-stresser) | Load-test a chain | Apache-2.0 | 2026-11-24 |

## Token and protocol data

| Repo | Use it for | Updated |
|---|---|---|
| [injective-lists](https://github.com/InjectiveLabs/injective-lists) | Token names, logos and decimals as JSON | 2026-12-14 |
| [injective-proto](https://github.com/InjectiveLabs/injective-proto) | All protobuf definitions, with zips for C++, C#, Java, Python and Rust | 2026-11-20 |
| [api-exchange-docs](https://github.com/InjectiveLabs/api-exchange-docs) | Source of the [API reference](https://api.injective.exchange) | 2026-11-20 |
| [injective-docs](https://github.com/InjectiveLabs/injective-docs) | Source of the docs site | 2026-12-13 |
| [design-md-injective](https://github.com/InjectiveLabs/design-md-injective) | Brand rules in a form AI tools can read | 2026-05-21 |

## Archived or superseded

| Repo | Use instead |
|---|---|
| [peggo](https://github.com/InjectiveLabs/peggo) | Moved into `injective-core`; binaries ship with each [release](https://github.com/InjectiveFoundation/injective-core/releases) |
| [injective-chain-releases](https://github.com/InjectiveLabs/injective-chain-releases) | [injective-core releases](https://github.com/InjectiveFoundation/injective-core/releases) |
| [testnet](https://github.com/InjectiveLabs/testnet) and [mainnet-config](https://github.com/InjectiveLabs/mainnet-config) | The [testnet](https://docs.injective.network/infra/join-a-network) and [mainnet](https://docs.injective.network/infra/run-node) node guides |
| [injective-docs-gitbook](https://github.com/InjectiveLabs/injective-docs-gitbook) | [injective-docs](https://github.com/InjectiveLabs/injective-docs) |
| [injective-ts-example](https://github.com/InjectiveLabs/injective-ts-example) | [injective-ts-examples](https://github.com/InjectiveLabs/injective-ts-examples) |
| [sdk-cpp](https://github.com/InjectiveLabs/sdk-cpp) | Not archived, but untouched since May 2023. Use the C++ protobuf zip. |
