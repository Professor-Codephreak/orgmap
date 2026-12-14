# Injective developer map

A guide to building on [Injective](https://injective.com/dev): its solutions, all 418 English docs pages, and the source code, linked and described. Checked 2026-12-13.

**[Browse it live](https://professor-codephreak.github.io/orgmap/injective/)**, or open `index.html`. It has search, and works from disk with no server.

## What do you want to build?

| Goal | Read first | Start from |
|---|---|---|
| A Solidity contract | [First EVM contract](https://docs.injective.network/developers-evm/smart-contracts) | [Foundry or Hardhat template](https://github.com/InjectiveLabs/inj-examples/tree/main/templates) |
| A dApp front end | [First EVM dApp](https://docs.injective.network/developers-evm/dapps) | [React template](https://github.com/InjectiveLabs/inj-examples/tree/main/templates/react) |
| A TypeScript app or bot | [injective-ts map](docs/injective-ts.md) | [injective-ts-examples](https://github.com/InjectiveLabs/injective-ts-examples) |
| A token | [Launch a Token](https://docs.injective.network/developers-defi/token-launch) | [MTS templates](https://github.com/InjectiveLabs/solidity-contracts/tree/master/src) |
| A regulated asset | [Issue Permissioned Assets](https://docs.injective.network/developers-defi/permissioned-assets) | [Hook examples](https://github.com/InjectiveLabs/solidity-contracts/blob/master/examples/PermissionsHookExamples.sol) |
| An exchange | [Exchange & Trading](https://docs.injective.network/developers-defi/exchange-overview) | [pdaas](https://github.com/InjectiveLabs/pdaas) |
| A trading bot | [Injective Trader](https://docs.injective.network/developers-defi/injective-trader) | [injective-trader](https://github.com/InjectiveLabs/injective-trader) |
| USDC payments | [USDC on Injective](https://docs.injective.network/developers-defi/usdc-stablecoin) | [USDC example](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/usdc) |
| A paid API | [x402](https://docs.injective.network/developers-ai/x402) | [x402 tutorial](https://github.com/Ninja-Labs-Devs/injective-x402-tutorial) |
| An AI agent | [AI SDK](https://docs.injective.network/developers-ai/ai-sdk) | [agent-skills](https://github.com/InjectiveLabs/agent-skills) |
| A Rust contract | [First CosmWasm contract](https://docs.injective.network/developers-cosmwasm/smart-contracts/your-first-smart-contract) | [injective-std](https://github.com/InjectiveLabs/injective-rust/tree/dev/packages/injective-std) |
| A node or validator | [Run a node](https://docs.injective.network/infra/run-node) | [Official binaries](https://github.com/InjectiveFoundation/injective-core/releases) |

## Know before you start

- **EVM or native?** Solidity contracts can use the native orderbook, tokens and staking through [precompiles](docs/modules.md#evm-precompiles). Pick CosmWasm only if you want Rust; uploading contracts to mainnet needs governance approval.
- **Use the MultiVM Token Standard.** An [MTS token](https://docs.injective.network/developers-evm/multivm-token-standard) has one balance across the EVM and native chain. A plain ERC-20 is invisible to the native orderbook.
- **The chain's source is now private.** Public code stops at v1.20.x, while mainnet runs v1.21.0.
- **The official docs contain errors,** including a wrong precompile address. See [findings](docs/findings.md).

## The maps

| Page | What's in it |
|---|---|
| [Solutions](docs/solutions.md) | Injective's five solutions, tied to docs and code |
| [injective-ts](docs/injective-ts.md) | The TypeScript SDK: packages, source and upgrade traps |
| [Docs map](docs/docs-map.md) | Every English docs page with a description |
| [Source map](docs/source-map.md) | Repositories by purpose |
| [Modules](docs/modules.md) | Chain modules and precompiles: docs, source, types |
| [InjectiveLabs repo map](maps/site/InjectiveLabs/REPOMAP.md) | All 190 InjectiveLabs repos in 17 categories, with each fork's upstream. Open `maps/site/index.html` for the visual version. |
| [Networks](docs/networks.md) | Chain IDs, endpoints, tokens, explorers, faucets |
| [/dev page](docs/dev-page.md) | Every link on injective.com/dev |
| [Findings](docs/findings.md) | Errors and gaps in the official resources |

## Keep it current

```bash
python3 scripts/build_map.py --refresh   # update the docs map and data files
python3 scripts/build_view.py            # update what index.html shows
python3 scripts/check_links.py           # check every link
```

All need only Python 3; the first also uses the `gh` CLI to list repos. If Injective publishes a page with no summary, the build stops and names it so you can describe it in `data/descriptions.json`. The other pages are written by hand, so check their dates.
