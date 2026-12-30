# nervos-ckb-playground

This repo is my learning playground for Nervos CKB: notes, a small TypeScript script, and a Python RPC explorer. It is for developers starting with CKB who want short, technical notes and runnable examples.

## What's inside

    nervos-ckb-playground/
    ├── notes/
    │   ├── 01-cell-model.md
    │   ├── 02-scripts.md
    │   ├── 03-ckb-vm-and-js-scripts.md
    │   ├── 04-devnet-and-resources.md
    │   └── 05-exact-16-bytes.md
    ├── hello-world/
    │   ├── contracts/hello-world/src/index.ts
    │   ├── contracts/exact-16-bytes/src/index.ts
    │   ├── tests/hello-world.mock.test.ts
    │   ├── tests/hello-world.devnet.test.ts
    │   ├── tests/exact-16-bytes.mock.test.ts
    │   └── scripts/ (build, deploy, add-contract)
    └── tools/
        ├── ckb_rpc.py
        └── test_ckb_rpc.py

## Notes

- [01-cell-model.md](notes/01-cell-model.md) - cells, capacity = storage (61 CKB minimum cell), live/dead cells, tx shape.
- [02-scripts.md](notes/02-scripts.md) - lock vs type scripts, hash_type, script groups, address = lock script.
- [03-ckb-vm-and-js-scripts.md](notes/03-ckb-vm-and-js-scripts.md) - CKB-VM (RISC-V), ckb-js-vm, how the hello-world contract is built/tested.
- [04-devnet-and-resources.md](notes/04-devnet-and-resources.md) - OffCKB devnet, testnet RPC + faucet, ecosystem map, links.
- [05-exact-16-bytes.md](notes/05-exact-16-bytes.md) - a type script that accepts only 16-byte cell data, and how script groups work in practice.

## Quick start

### Explore the chain (Python)

No dependencies. Python 3.10+. The script is read-only and never signs or sends transactions. Default network is testnet; use `--network devnet|testnet|mainnet` or `--rpc URL`.

    python tools/ckb_rpc.py tip
    python tools/ckb_rpc.py block N
    python tools/ckb_rpc.py tx HASH
    python tools/ckb_rpc.py decode ADDRESS
    python tools/ckb_rpc.py balance ADDRESS
    python tools/ckb_rpc.py cells ADDRESS --limit N

Real output:

    $ python tools/ckb_rpc.py --network testnet tip
    chain       : ckb_testnet
    tip block   : 23,411,865
    block hash  : 0xe96c6d6a9944e101b59ce503761130e08009430f1139ff9a282a3acb8d438656
    timestamp   : 2026-12-17 01:41:12 UTC
    epoch       : 14384 (1013/1800)

Run tests:

    python -m unittest discover -s tools

### Scripts (TypeScript)

Needs Node.js 20+, pnpm, and OffCKB 0.5.1. Tested on Windows.

    cd hello-world
    pnpm install
    pnpm run build          # dist/hello-world.bc, dist/exact-16-bytes.bc
    pnpm exec jest mock     # mock tests, no node needed
    # devnet test:
    offckb node             # another terminal
    pnpm run deploy
    # create .env with PRIVATE_KEY=<an OffCKB devnet test key from `offckb accounts`>
    pnpm exec jest tests/hello-world.devnet.test.ts

## Safety

- `tools/ckb_rpc.py` is read-only. It never signs or sends transactions.
- Use only throwaway devnet/testnet keys.
- `.env` is git-ignored.
- Never commit a key that controls real funds.

## Status / next steps

- Learning Nervos CKB, applying to the CKBuilders program.
- Done: a type script that accepts only outputs with exactly 16 bytes of data.
- Next exercise: a counter type script (output data = input data + 1).
- After that: a small developer tool for CKB.

## License

MIT, see [LICENSE](LICENSE).
