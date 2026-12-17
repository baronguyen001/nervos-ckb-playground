# 04 · Local devnet and learning resources

## OffCKB devnet

[OffCKB](https://github.com/ckb-devrel/offckb) starts a local CKB chain with prefunded test accounts.

```bash
npm install -g @offckb/cli
offckb node          # terminal 1: run the devnet (RPC on http://127.0.0.1:8114)
offckb accounts      # prefunded devnet accounts (test keys only)
offckb clean         # reset the chain
```

Then point the explorer at it:

```bash
python tools/ckb_rpc.py --network devnet tip
```

Tested here with OffCKB 0.5.1 and ckb-debugger 1.1.2 on Windows.

## Testnet

- Public RPC: `https://testnet.ckb.dev/` (used by `tools/ckb_rpc.py --network testnet`)
- Faucet: https://faucet.nervos.org
- Use a fresh wallet for testnet. Never reuse a key that holds real funds.

## Ecosystem map (as of December 2026)

- **CCC**: main TypeScript SDK for dApps and wallets.
- **Spore / Cluster**: on-chain NFT protocol.
- **xUDT**: fungible token standard.
- **RGB++**: Bitcoin-bound assets using CKB as the verification layer.
- **Fiber Network**: payment channel network (Lightning-style).
- **Nervos DAO**: deposit CKB to offset secondary issuance.

## Resources

- Docs, quick start: https://docs.nervos.org/docs/getting-started/quick-start
- JS Script quick start: https://docs.nervos.org/docs/script/js/js-quick-start
- CKB Academy: https://academy.ckb.dev/courses
- RFCs (address format is RFC 0021): https://github.com/nervosnetwork/rfcs
- JSON-RPC reference: https://github.com/nervosnetwork/ckb/blob/develop/rpc/README.md
- Community forum: https://talk.nervos.org
