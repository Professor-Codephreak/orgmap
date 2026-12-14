# Injective solutions map

Injective sells five [solutions](https://injective.com/dev). This page ties each one to the docs and code behind it. Text under "Injective's pitch" is marketing copy, not something tested here.

- [AI and agents](#ai-and-agents)
- [Perpetuals and exchanges](#perpetuals-and-exchanges)
- [Tokenization](#tokenization)
- [Stablecoins and payments](#stablecoins-and-payments)
- [Institutional infrastructure](#institutional-infrastructure)

## AI and agents

[Solution page](https://injective.com/solutions/ai). **Injective's pitch:** agents that trade, pay and run workflows, connected through one MCP interface.

**Start with** the [AI SDK](https://docs.injective.network/developers-ai/ai-sdk). `npm install -g @injectivelabs/ainj`, then `ainj install`, sets up the CLI, both MCP servers and the skills. It's at version 0.1.0, and its source repo is not public.

| Piece | Docs | Source |
|---|---|---|
| Trading MCP server: wallets, markets, perps, transfers, bridging | [MCP server](https://docs.injective.network/developers-ai/mcp) | [mcp-server](https://github.com/InjectiveLabs/mcp-server) |
| Docs search MCP at `https://docs.injective.network/mcp` | [Docs MCP](https://docs.injective.network/developers-ai/documentation-mcp) | Hosted |
| Agent skills for Claude Code and Codex | [EVM](https://docs.injective.network/developers-ai/injective-evm-developer-skill), [trading](https://docs.injective.network/developers-ai/injective-trading-skills), [CLI](https://docs.injective.network/developers-ai/injective-cli-skill), [MCP](https://docs.injective.network/developers-ai/injective-mcp-servers-skill) | [agent-skills](https://github.com/InjectiveLabs/agent-skills/tree/master/skills) |
| Paid API calls in USDC | [x402](https://docs.injective.network/developers-ai/x402) | [x402 tutorial](https://github.com/Ninja-Labs-Devs/injective-x402-tutorial); the `@injectivelabs/x402` repo is not public |
| Onchain agent identity (ERC-8004) | None on the docs site | [injective-agent-sdk](https://github.com/InjectiveLabs/injective-agent-sdk), [registry](https://agents.injective.com/) |
| Older chat agents | None on the docs site | [iAgent](https://github.com/InjectiveLabs/iAgent) (Python), [iagent-ts](https://github.com/InjectiveLabs/iagent-ts) (Eliza); last updated early 2025 |

**Take care:** the trading MCP server can move real funds. Set `INJECTIVE_NETWORK` to testnet first; the docs' sample config uses mainnet.

**No docs or code found for:** GPU-compute settlement and the compliance, lending and orchestration agents the page describes.

## Perpetuals and exchanges

[Solution page](https://injective.com/solutions/perpetuals). **Injective's pitch:** an orderbook in the chain itself, with liquidity shared by every app.

**Start with** [Exchange & Trading](https://docs.injective.network/developers-defi/exchange-overview). Apps earn [40% of the trading fees](https://docs.injective.network/defi/trading/fees) on orders they originate.

| You want to | Docs | Source |
|---|---|---|
| Launch a branded DEX | [DEX example](https://docs.injective.network/developers/dapps/example-dex) | [pdaas](https://github.com/InjectiveLabs/pdaas), [injective-helix-demo](https://github.com/InjectiveLabs/injective-helix-demo) |
| Trade from Solidity | [Exchange](https://docs.injective.network/developers-evm/exchange-precompile) and [swap](https://docs.injective.network/developers-evm/swap-precompile) precompiles | [Exchange.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/Exchange.sol), [Swap.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/Swap.sol) |
| Trade from TypeScript | [Exchange messages](https://docs.injective.network/developers-native/examples/exchange) | [injective-ts](injective-ts.md) |
| Run a trading bot | [Injective Trader](https://docs.injective.network/developers-defi/injective-trader) | [injective-trader](https://github.com/InjectiveLabs/injective-trader) |
| Quote as a market maker (RFQ) | None on the docs site | [injective-rfq-toolkit](https://github.com/InjectiveLabs/injective-rfq-toolkit) |
| List a market | [Launch a Market](https://docs.injective.network/developers-defi/market-launch) | [Exchange module](modules.md) |
| Supply your own prices | [Provider Oracle](https://docs.injective.network/developers-defi/provider-oracle) | [Oracle module](modules.md) |
| Liquidate positions | [Performing liquidations](https://docs.injective.network/defi/trading/margin-performing-liquidations) | [injective-liquidator-bot](https://github.com/InjectiveLabs/injective-liquidator-bot) (2024) |
| Earn maker rewards | [Open Liquidity Program](https://docs.injective.network/defi/open-liquidity-program/introduction) | REST calls on the [tracking page](https://docs.injective.network/defi/open-liquidity-program/performance-tracking) |

**Take care:** the page advertises prediction markets, and the docs still cover [binary options](https://docs.injective.network/developers-native/injective/exchange/02_binary_options_markets). The v1.21 TypeScript SDK removed binary-options messages to match a core change. Confirm support with Injective before building on them.

**No docs or code found for:** onchain options.

## Tokenization

[Solution page](https://injective.com/solutions/tokenization). **Injective's pitch:** issue real-world assets with built-in compliance and immediate trading.

**Start with** [Issue Permissioned Assets](https://docs.injective.network/developers-defi/permissioned-assets), a step-by-step guide from token to compliant market.

| Step | Docs | Source |
|---|---|---|
| 1. Create the token | [Launch a Token](https://docs.injective.network/developers-defi/token-launch) | [TokenFactory module](modules.md) |
| 2. Set roles and rules | [Permissions](https://docs.injective.network/developers-native/injective/permissions) | [Permissions module](modules.md) |
| 3. Add KYC checks in Solidity | [Permissioned MTS tokens](https://docs.injective.network/developers-evm/permissioned-multivm-token) | [PermissionsHook.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/PermissionsHook.sol), [examples](https://github.com/InjectiveLabs/solidity-contracts/blob/master/examples/PermissionsHookExamples.sol) |
| 4. Make it usable in the EVM | [MultiVM Token Standard](https://docs.injective.network/developers-evm/multivm-token-standard), [ERC20 module](https://docs.injective.network/developers-evm/erc20-module) | [BankERC20.sol](https://github.com/InjectiveLabs/solidity-contracts/blob/master/src/BankERC20.sol) |
| 5. Open a market | [Launch a Market](https://docs.injective.network/developers-defi/market-launch) | [Exchange module](modules.md) |

Already have an Ethereum token? Use [Bridge & Deploy a Token](https://docs.injective.network/developers-defi/bridge-deploy) instead of step 1.

**Take care:** `--allow-admin-burn` can only be set when the token is created. Without it, an issuer can never burn tokens held by another address, and burns through the paired ERC-20 contract will fail.

Synthetic exposure is a different product: see [iAssets](https://docs.injective.network/defi/trading/derivatives-iassets).

## Stablecoins and payments

[Solution page](https://injective.com/solutions/stablecoins). **Injective's pitch:** native USDC, sub-second finality and near-zero fees.

**Start with** [USDC on Injective](https://docs.injective.network/developers-defi/usdc-stablecoin) for addresses, then the [CCTP guide](https://docs.injective.network/developers-defi/usdc-cctp-tutorial).

| You want to | Docs | Source |
|---|---|---|
| Move USDC between chains | [CCTP guide](https://docs.injective.network/developers-defi/usdc-cctp-tutorial) | [USDC example](https://github.com/InjectiveLabs/inj-examples/tree/main/examples/usdc), [demo app](https://github.com/injective-dev/usdc-cctp-injective-demo) |
| Charge per API call | [x402](https://docs.injective.network/developers-ai/x402) | [x402 tutorial](https://github.com/Ninja-Labs-Devs/injective-x402-tutorial) |
| Pay users' gas | [Web3 Gateway](https://docs.injective.network/developers-native/transactions/web3-gateway), [fee grants](https://docs.injective.network/developers-native/examples/feegrant) | [core/tx](https://github.com/InjectiveLabs/injective-ts/tree/master/packages/sdk-ts/src/core/tx) |
| Study a regulated stablecoin's transfer rules | [Permissioned MTS tokens](https://docs.injective.network/developers-evm/permissioned-multivm-token) | [PermissionsHook_Inj.sol](https://github.com/InjectiveLabs/stablecoin-evm/blob/fiattoken-inj/contracts/v2/PermissionsHook_Inj.sol) |

**No docs or code found for:** scheduled payments, ERP reconciliation and neobank tooling.

## Institutional infrastructure

[Solution page](https://injective.com/solutions/infrastructure). **Injective's pitch:** private pilots, permissioned access, custody partners and custom markets.

**Start with** [Issue Permissioned Assets](https://docs.injective.network/developers-defi/permissioned-assets) for access control and [Network Architecture](https://docs.injective.network/infra/network-architecture) for running your own nodes.

| You want to | Docs | Source |
|---|---|---|
| Run a node | [Mainnet](https://docs.injective.network/infra/run-node), [testnet](https://docs.injective.network/infra/join-a-network), [hardware](https://docs.injective.network/infra/hardware) | [Release binaries](https://github.com/InjectiveFoundation/injective-core/releases) |
| Run a validator | [Setup](https://docs.injective.network/infra/validator-mainnet), [troubleshooting](https://docs.injective.network/infra/coordinated-upgrades) | [Peggo at v1.20.x](https://github.com/InjectiveFoundation/injective-core/tree/de8a811d4c198b2723a52453cb6b61ee6c38b931/peggo) |
| Serve Ethereum JSON-RPC | [EVM Gateway](https://docs.injective.network/developers-evm/evm-gateway) | [evm-gateway](https://github.com/InjectiveLabs/evm-gateway) |
| Run your own indexer | [Indexer API](https://docs.injective.network/developers/concepts/indexer-api) | [injective-indexer-releases](https://github.com/InjectiveLabs/injective-indexer-releases) |
| Route across archival nodes | [Archival setup](https://docs.injective.network/infra/archival-setup) | [stitch](https://github.com/InjectiveLabs/stitch) |
| Buy hosted nodes | [Premium endpoints](https://docs.injective.network/infra/premium-endpoints) | Third parties |

**No docs or code found for:** the fully private environments and the Fireblocks and BitGo custody setup. The page's route for those is "Get in Touch".
