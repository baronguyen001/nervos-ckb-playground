# 02 · Scripts: lock and type

On CKB, a smart contract is called a **Script**. A script does not change state; it only
**verifies** a transaction someone else built. It runs and exits:

- exit code `0` → the transaction is accepted
- anything else → the transaction is rejected

## Script structure

```text
Script {
  code_hash: H256   // which code to run
  hash_type: byte   // how to find that code
  args:      bytes  // parameters, e.g. the owner's pubkey hash
}
```

`hash_type` tells the node how to match `code_hash` against the cells in `cell_deps`:

- `data` / `data1` / `data2`: `code_hash` is the hash of the code cell's **data** (the binary itself).
  Pinned to an exact binary. The suffix selects the CKB-VM version.
- `type`: `code_hash` is the hash of the code cell's **type script**. Lets the code be upgraded
  while scripts keep pointing at the same identifier (this is how the default secp256k1 lock works).

## Lock script vs type script

| | Lock script | Type script |
|---|---|---|
| Question it answers | Who may spend this cell? | Is this state transition valid? |
| Runs for | input cells only | input **and** output cells |
| Typical use | signature check, multisig, time lock | tokens (xUDT), NFTs (Spore), counters, DAO |

- Scripts run per **script group**: all cells in a transaction with the same script are verified
  by one execution, which can loop over every cell in its group.
- Output lock scripts are **not** executed. Anyone can send you a cell; only spending checks the lock.

## Address = lock script

A CKB address (RFC 0021, full format) is just a lock script encoded with bech32m:
`0x00 | code_hash | hash_type | args`, prefixed with `ckb` (mainnet) or `ckt` (testnet).

```bash
python tools/ckb_rpc.py decode ckb1qzda0cr08m85hc8jlnfp3zer7xulejywt49kt2rr0vthywaa50xwsqdnnw7qkdnnclfkg59uzn8umtfd2kwxceqxwquc4
```

```json
{
  "network": "mainnet",
  "code_hash": "0x9bd7e06f3ecf4be0f2fcd2188b23f1b9fcc88e5d4b65a8637b17723bbda3cce8",
  "hash_type": "type",
  "args": "0xb39bbc0b3673c7d36450bc14cfcdad2d559c6c64"
}
```

That `code_hash` is the default secp256k1/blake160 lock; `args` is the 20-byte hash of the owner's public key.
Balance queries work the same way: the indexer RPC `get_cells_capacity` takes a lock script, not an "account".
