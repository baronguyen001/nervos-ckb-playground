import * as bindings from '@ckb-js-std/bindings';
import { HighLevel } from '@ckb-js-std/core';

// 16 bytes = one little-endian u128, the size xUDT/sUDT use for a token amount.
const DATA_SIZE = 16;
const ERROR_WRONG_DATA_SIZE = 10;

// Type script: every new cell that carries this script must hold exactly 16 bytes of data.
function main(): number {
  // GROUP_OUTPUT = only the outputs with this same type script, not all outputs of the transaction.
  for (const data of new HighLevel.QueryIter(bindings.loadCellData, bindings.SOURCE_GROUP_OUTPUT)) {
    if (data.byteLength !== DATA_SIZE) return ERROR_WRONG_DATA_SIZE;
  }
  // Inputs are not checked, so an old cell can always be consumed.
  return 0;
}

bindings.exit(main());
