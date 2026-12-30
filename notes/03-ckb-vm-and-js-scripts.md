# 03 · CKB-VM and Scripts in TypeScript

## CKB-VM

- Scripts run in **CKB-VM**, a RISC-V virtual machine. Any language that compiles to RISC-V can be used:
  Rust and C are the most common.
- Execution is metered in **cycles**; each transaction and block has a cycle limit.
- Scripts read the transaction through **syscalls** (load script, load cell, load cell data, load witness...).

## ckb-js-vm: Scripts in JavaScript/TypeScript

[ckb-js-vm](https://github.com/nervosnetwork/ckb-js-vm) is a JavaScript engine (QuickJS) compiled
to RISC-V and deployed on chain. A JS/TS contract is bundled and compiled to bytecode, stored in its
own cell, and executed by ckb-js-vm.

So a script that uses a JS contract has two layers:

```text
Script {
  code_hash: <ckb-js-vm>                 // the interpreter
  hash_type: <ckb-js-vm hash type>
  args: 0x0000                           // 2 reserved bytes
        | <code hash of the .bc cell>    // 32 bytes: which JS bytecode to run
        | <hash type of the .bc cell>    // 1 byte
        | <contract's own args>          // here: 32 zero bytes
}
```

This layout is visible in [`hello-world/tests/hello-world.mock.test.ts`](../hello-world/tests/hello-world.mock.test.ts).

## The hello-world contract

[`hello-world/contracts/hello-world/src/index.ts`](../hello-world/contracts/hello-world/src/index.ts)
loads its own script, logs it, and returns `0`:

```ts
function main(): number {
  log.setLevel(log.LogLevel.Debug);
  let script = bindings.loadScript();
  log.debug(`hello-world script loaded: ${JSON.stringify(script)}`);
  return 0;
}
bindings.exit(main());
```

Build pipeline (`pnpm run build`): TypeScript → esbuild bundle (`dist/hello-world.js`) → bytecode (`dist/hello-world.bc`).

## Two ways to test

- **Mock test** (`ckb-testtool`): builds a fake transaction with mocked cells and runs it in
  `ckb-debugger`. No node needed, fast. The contract is used as a type script on one input and two outputs.
- **Devnet test**: sends a real transaction to a local OffCKB devnet. Needs `offckb node`,
  `pnpm run deploy` first, and a devnet key in `.env`.

## Next exercises

1. Make `main()` return `1` and read the failure message.
2. Accept only if every output's data is exactly 16 bytes. Done: [05-exact-16-bytes.md](05-exact-16-bytes.md).
3. A counter type script: output data must equal input data + 1.
