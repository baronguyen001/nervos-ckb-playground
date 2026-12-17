# 01 · The Cell Model

CKB stores state in **cells**. A cell is a generalized Bitcoin UTXO: it holds CKB *and* arbitrary data.

## Anatomy of a cell

| Field      | Meaning                                                                 |
|------------|-------------------------------------------------------------------------|
| `capacity` | Amount of CKB in the cell, in shannons (1 CKB = 10^8 shannons)          |
| `lock`     | Script that decides **who can spend** the cell (ownership)              |
| `type`     | Optional script that decides **how the cell may change** (rules/state)  |
| `data`     | Raw bytes: token amount, NFT content, contract code, app state...      |

## Capacity = storage

- Each byte a cell occupies on chain needs 1 CKB of capacity.
- Occupied bytes = 8 (capacity field) + lock script + type script + data.
- The smallest common cell (secp256k1 lock, 20-byte args, no type, no data) is
  8 + 32 + 1 + 20 = **61 bytes → at least 61 CKB**. You can see this in practice:
  sending less than 61 CKB to a new address fails.
- So CKB is both a token and "rent-free state space": holding it lets you keep data on chain.

## Live and dead cells

- A **live cell** is unspent. A transaction consumes live cells (inputs) and creates new ones (outputs).
- Consumed cells become **dead**: state is never mutated in place, it is replaced.
- An input points to a cell by its **out point**: `tx_hash` + `index`.

## Transaction shape

- `inputs`: out points of cells to consume.
- `outputs` + `outputs_data`: the new cells.
- `cell_deps`: cells that are read but not consumed, usually the **code** of the scripts used.
- `header_deps`: block headers the scripts may read.
- `witnesses`: signatures and other proof data.
- Rule of thumb: sum(input capacity) ≥ sum(output capacity); the difference is the fee.

## Try it

```bash
python tools/ckb_rpc.py --network testnet block 1000
python tools/ckb_rpc.py --network testnet tx <tx_hash>
python tools/ckb_rpc.py --network testnet cells <ckt1... address> --limit 5
```

`cells` lists the live cells locked by an address: each line is one out point with its capacity,
whether it has a type script, and how many data bytes it carries.
