import { hexFrom, Transaction, hashTypeToBytes } from '@ckb-ccc/core';
import { readFileSync } from 'fs';
import { Resource, Verifier, DEFAULT_SCRIPT_ALWAYS_SUCCESS, DEFAULT_SCRIPT_CKB_JS_VM } from 'ckb-testtool';

const ERROR_WRONG_DATA_SIZE = 10;
const bytes = (size: number) => hexFrom(new Uint8Array(size).fill(1));

// `typed`: data sizes of outputs that carry the contract. `untyped`: outputs without any type script.
function buildVerifier({ input = 16, typed = [] as number[], untyped = [] as number[] }) {
  const resource = Resource.default();
  const tx = Transaction.default();
  const type = resource.deployCell(hexFrom(readFileSync(DEFAULT_SCRIPT_CKB_JS_VM)), tx, false);
  const lock = resource.deployCell(hexFrom(readFileSync(DEFAULT_SCRIPT_ALWAYS_SUCCESS)), tx, false);
  const contract = resource.deployCell(hexFrom(readFileSync('dist/exact-16-bytes.bc')), tx, false);
  type.args = hexFrom(
    '0x0000' + contract.codeHash.slice(2) + hexFrom(hashTypeToBytes(contract.hashType)).slice(2) + '00'.repeat(32),
  );

  tx.inputs.push(Resource.createCellInput(resource.mockCell(lock, type, bytes(input))));
  for (const size of typed) {
    tx.outputs.push(Resource.createCellOutput(lock, type));
    tx.outputsData.push(bytes(size));
  }
  for (const size of untyped) {
    tx.outputs.push(Resource.createCellOutput(lock));
    tx.outputsData.push(bytes(size));
  }
  return Verifier.from(resource, tx);
}

describe('exact-16-bytes contract', () => {
  test('accepts outputs with exactly 16 bytes', async () => {
    await buildVerifier({ typed: [16, 16] }).verifySuccess();
  });

  test.each([0, 15, 17, 32])('rejects an output with %i bytes', async (size) => {
    await buildVerifier({ typed: [size] }).verifyFailure(ERROR_WRONG_DATA_SIZE);
  });

  test('checks every output in the group, not only the first', async () => {
    await buildVerifier({ typed: [16, 16, 15] }).verifyFailure(ERROR_WRONG_DATA_SIZE);
  });

  test('ignores outputs that do not carry the script', async () => {
    await buildVerifier({ typed: [16], untyped: [0, 5] }).verifySuccess();
  });

  test('lets a cell be consumed without creating a new one', async () => {
    await buildVerifier({ input: 3, untyped: [0] }).verifySuccess();
  });
});
