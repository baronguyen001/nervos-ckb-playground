#!/usr/bin/env python3
"""Small read-only CLI for exploring CKB through its JSON-RPC.

Standard library only. It never signs or sends transactions.

Examples:
    python tools/ckb_rpc.py --network testnet tip
    python tools/ckb_rpc.py --network testnet block 1000
    python tools/ckb_rpc.py --network testnet tx 0x<tx_hash>
    python tools/ckb_rpc.py --network testnet decode ckb1...
    python tools/ckb_rpc.py --network testnet balance ckt1...
    python tools/ckb_rpc.py --network devnet cells ckt1... --limit 5
"""

from __future__ import annotations

import argparse
import json
import sys
import urllib.request
from datetime import datetime, timezone

NETWORKS = {
    # OffCKB local devnet (`offckb node`)
    "devnet": "http://127.0.0.1:8114",
    # Public nodes run by the Nervos team, with the indexer RPC built in
    "testnet": "https://testnet.ckb.dev/",
    "mainnet": "https://mainnet.ckb.dev/",
}

SHANNONS_PER_CKB = 100_000_000
HASH_TYPES = {0: "data", 1: "type", 2: "data1", 4: "data2"}

# ---------------------------------------------------------------------------
# JSON-RPC
# ---------------------------------------------------------------------------


class RpcError(Exception):
    pass


def rpc_call(url: str, method: str, params: list, timeout: float = 20.0):
    body = json.dumps({"id": 1, "jsonrpc": "2.0", "method": method, "params": params}).encode()
    req = urllib.request.Request(
        url,
        data=body,
        headers={"Content-Type": "application/json", "User-Agent": "nervos-ckb-playground"},
    )
    with urllib.request.urlopen(req, timeout=timeout) as resp:
        payload = json.load(resp)
    if payload.get("error"):
        raise RpcError(f"{method}: {payload['error']}")
    return payload["result"]


# ---------------------------------------------------------------------------
# Helpers
# ---------------------------------------------------------------------------


def hex_to_int(value: str) -> int:
    return int(value, 16)


def shannons_to_ckb(value: int) -> str:
    whole, frac = divmod(value, SHANNONS_PER_CKB)
    text = f"{whole:,}"
    if frac:
        text += "." + f"{frac:08d}".rstrip("0")
    return f"{text} CKB"


def format_timestamp(ms_hex: str) -> str:
    ts = hex_to_int(ms_hex) / 1000
    return datetime.fromtimestamp(ts, tz=timezone.utc).strftime("%Y-%m-%d %H:%M:%S UTC")


def parse_epoch(epoch_hex: str) -> str:
    """Epoch is packed as number (24 bits) | index (16 bits) | length (16 bits)."""
    value = hex_to_int(epoch_hex)
    number = value & 0xFFFFFF
    index = (value >> 24) & 0xFFFF
    length = (value >> 40) & 0xFFFF
    return f"{number} ({index}/{length})"


# ---------------------------------------------------------------------------
# CKB address decoding (RFC 0021, full format, bech32m)
# ---------------------------------------------------------------------------

BECH32_CHARSET = "qpzry9x8gf2tvdw0s3jn54khce6mua7l"
BECH32M_CONST = 0x2BC830A3


def _polymod(values: list[int]) -> int:
    gen = [0x3B6A57B2, 0x26508E6D, 0x1EA119FA, 0x3D4233DD, 0x2A1462B3]
    chk = 1
    for v in values:
        top = chk >> 25
        chk = (chk & 0x1FFFFFF) << 5 ^ v
        for i in range(5):
            chk ^= gen[i] if ((top >> i) & 1) else 0
    return chk


def _hrp_expand(hrp: str) -> list[int]:
    return [ord(c) >> 5 for c in hrp] + [0] + [ord(c) & 31 for c in hrp]


def _convert_bits(data: list[int], from_bits: int, to_bits: int, pad: bool) -> list[int]:
    acc = bits = 0
    out = []
    maxv = (1 << to_bits) - 1
    for value in data:
        acc = (acc << from_bits) | value
        bits += from_bits
        while bits >= to_bits:
            bits -= to_bits
            out.append((acc >> bits) & maxv)
    if pad and bits:
        out.append((acc << (to_bits - bits)) & maxv)
    elif not pad and (bits >= from_bits or ((acc << (to_bits - bits)) & maxv)):
        raise ValueError("invalid padding")
    return out


def encode_address(code_hash: str, hash_type: str, args: str, hrp: str = "ckb") -> str:
    type_byte = {v: k for k, v in HASH_TYPES.items()}[hash_type]
    payload = [0x00] + list(bytes.fromhex(code_hash[2:])) + [type_byte] + list(bytes.fromhex(args[2:]))
    data = _convert_bits(payload, 8, 5, True)
    checksum_input = _hrp_expand(hrp) + data + [0] * 6
    polymod = _polymod(checksum_input) ^ BECH32M_CONST
    checksum = [(polymod >> 5 * (5 - i)) & 31 for i in range(6)]
    return hrp + "1" + "".join(BECH32_CHARSET[d] for d in data + checksum)


def decode_address(address: str) -> dict:
    """Decode a full-format CKB address into its lock script."""
    address = address.strip().lower()
    hrp, sep, rest = address.rpartition("1")
    if not sep or hrp not in ("ckb", "ckt") or len(rest) < 7:
        raise ValueError("not a CKB address (expected ckb1... or ckt1...)")
    data = [BECH32_CHARSET.index(c) for c in rest]
    if _polymod(_hrp_expand(hrp) + data) != BECH32M_CONST:
        raise ValueError("bad checksum or not bech32m (old short/full formats are deprecated)")
    payload = bytes(_convert_bits(data[:-6], 5, 8, False))
    if payload[0] != 0x00:
        raise ValueError(f"unsupported address format 0x{payload[0]:02x}, only full format 0x00")
    if len(payload) < 34:
        raise ValueError("payload too short")
    hash_type = HASH_TYPES.get(payload[33])
    if hash_type is None:
        raise ValueError(f"unknown hash_type byte {payload[33]}")
    return {
        "network": "mainnet" if hrp == "ckb" else "testnet/devnet",
        "code_hash": "0x" + payload[1:33].hex(),
        "hash_type": hash_type,
        "args": "0x" + payload[34:].hex(),
    }


def lock_from_address(address: str) -> dict:
    decoded = decode_address(address)
    return {k: decoded[k] for k in ("code_hash", "hash_type", "args")}


# ---------------------------------------------------------------------------
# Commands
# ---------------------------------------------------------------------------


def cmd_tip(url: str, _args) -> None:
    header = rpc_call(url, "get_tip_header", [])
    chain = rpc_call(url, "get_blockchain_info", [])
    print(f"chain       : {chain['chain']}")
    print(f"tip block   : {hex_to_int(header['number']):,}")
    print(f"block hash  : {header['hash']}")
    print(f"timestamp   : {format_timestamp(header['timestamp'])}")
    print(f"epoch       : {parse_epoch(header['epoch'])}")


def cmd_block(url: str, args) -> None:
    block = rpc_call(url, "get_block_by_number", [hex(args.number)])
    if block is None:
        print("block not found")
        return
    header = block["header"]
    print(f"block       : {hex_to_int(header['number']):,}")
    print(f"hash        : {header['hash']}")
    print(f"timestamp   : {format_timestamp(header['timestamp'])}")
    print(f"transactions: {len(block['transactions'])}")
    for tx in block["transactions"]:
        total = sum(hex_to_int(o["capacity"]) for o in tx["outputs"])
        print(f"  {tx['hash']}  outputs={len(tx['outputs'])}  {shannons_to_ckb(total)}")


def cmd_tx(url: str, args) -> None:
    result = rpc_call(url, "get_transaction", [args.hash])
    if result is None or result.get("transaction") is None:
        print("transaction not found")
        return
    tx = result["transaction"]
    print(f"status      : {result['tx_status']['status']}")
    print(f"inputs      : {len(tx['inputs'])}")
    for i in tx["inputs"]:
        prev = i["previous_output"]
        print(f"  from {prev['tx_hash']}#{hex_to_int(prev['index'])}")
    print(f"outputs     : {len(tx['outputs'])}")
    for idx, (out, data) in enumerate(zip(tx["outputs"], tx["outputs_data"])):
        lock = out["lock"]
        addr = encode_address(lock["code_hash"], lock["hash_type"], lock["args"], args.hrp)
        type_info = " +type" if out.get("type") else ""
        data_len = (len(data) - 2) // 2
        print(f"  #{idx} {shannons_to_ckb(hex_to_int(out['capacity']))} -> {addr}{type_info} data={data_len}B")


def cmd_decode(_url: str, args) -> None:
    print(json.dumps(decode_address(args.address), indent=2))


def _search_key(address: str) -> dict:
    return {"script": lock_from_address(address), "script_type": "lock"}


def cmd_balance(url: str, args) -> None:
    result = rpc_call(url, "get_cells_capacity", [_search_key(args.address)])
    if result is None:
        print("no live cells")
        return
    print(f"capacity    : {shannons_to_ckb(hex_to_int(result['capacity']))}")
    print(f"at block    : {hex_to_int(result['block_number']):,}")


def cmd_cells(url: str, args) -> None:
    result = rpc_call(url, "get_cells", [_search_key(args.address), "desc", hex(args.limit)])
    cells = result["objects"]
    if not cells:
        print("no live cells")
        return
    for cell in cells:
        out = cell["output"]
        point = cell["out_point"]
        data_len = (len(cell.get("output_data") or "0x") - 2) // 2
        type_info = " +type" if out.get("type") else ""
        print(
            f"{point['tx_hash']}#{hex_to_int(point['index'])}  "
            f"{shannons_to_ckb(hex_to_int(out['capacity']))}{type_info}  data={data_len}B  "
            f"block={hex_to_int(cell['block_number']):,}"
        )


def build_parser() -> argparse.ArgumentParser:
    parser = argparse.ArgumentParser(description="Read-only CKB JSON-RPC explorer")
    parser.add_argument("--network", choices=NETWORKS, default="testnet")
    parser.add_argument("--rpc", help="custom RPC URL (overrides --network)")
    sub = parser.add_subparsers(dest="command", required=True)

    sub.add_parser("tip", help="latest block header").set_defaults(func=cmd_tip)

    p = sub.add_parser("block", help="block by number")
    p.add_argument("number", type=int)
    p.set_defaults(func=cmd_block)

    p = sub.add_parser("tx", help="transaction by hash")
    p.add_argument("hash")
    p.set_defaults(func=cmd_tx)

    p = sub.add_parser("decode", help="decode a CKB address into its lock script (offline)")
    p.add_argument("address")
    p.set_defaults(func=cmd_decode)

    p = sub.add_parser("balance", help="total capacity of live cells locked by an address")
    p.add_argument("address")
    p.set_defaults(func=cmd_balance)

    p = sub.add_parser("cells", help="live cells locked by an address")
    p.add_argument("address")
    p.add_argument("--limit", type=int, default=10)
    p.set_defaults(func=cmd_cells)
    return parser


def main(argv: list[str] | None = None) -> int:
    args = build_parser().parse_args(argv)
    url = args.rpc or NETWORKS[args.network]
    args.hrp = "ckb" if args.network == "mainnet" and not args.rpc else "ckt"
    try:
        args.func(url, args)
    except (RpcError, ValueError, OSError) as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    sys.exit(main())
