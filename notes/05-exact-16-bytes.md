# Exercise: accept only 16-byte cell data

Contract: [`exact-16-bytes/src/index.ts`](../hello-world/contracts/exact-16-bytes/src/index.ts).
Tests: [`exact-16-bytes.mock.test.ts`](../hello-world/tests/exact-16-bytes.mock.test.ts).

It is a type script. A new cell that carries it must hold exactly 16 bytes of data, otherwise the
transaction fails with error code `10`. 16 bytes is the size of a little-endian `u128`, which is
how sUDT and xUDT store a token amount.

## Points to remember

- **Group outputs, not all outputs.** `SOURCE_GROUP_OUTPUT` returns only the outputs with the same
  type script. With `SOURCE_OUTPUT` the contract would also reject a plain CKB change cell in the same
  transaction, because its data is empty.
- **Loop until `INDEX_OUT_OF_BOUND`.** There is no "count outputs" call. You load index 0, 1, 2... until
  the syscall returns that error. `HighLevel.QueryIter` does this loop. Checking only index 0 would let a
  bad second output through.
- **Inputs are not checked.** The script also runs when a cell is consumed. With no output in the group
  the loop ends at once and the script returns `0`, so a cell can always be spent.
- **It checks size only.** Any 16 bytes pass. It does not stop anyone from creating a larger number, so
  this is not a token. A token also has to compare the input total with the output total.

## Tests

| Case | Expected |
| --- | --- |
| two outputs, 16 bytes each | pass |
| one output with 0, 15, 17 or 32 bytes | error 10 |
| outputs with 16, 16 and 15 bytes | error 10 |
| one 16-byte output plus outputs without the script (0 and 5 bytes) | pass |
| cell consumed, no new cell with the script | pass |

Run them from `hello-world/`:

    pnpm run build
    pnpm exec jest tests/exact-16-bytes.mock.test.ts

These are mock tests in `ckb-debugger`. The contract has not been deployed to devnet or testnet.

## Next

A counter type script: output data must equal input data + 1.
