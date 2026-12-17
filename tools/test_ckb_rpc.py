"""Offline tests for ckb_rpc.py. Run: python -m unittest discover -s tools"""

import unittest

import ckb_rpc

# Test vector from RFC 0021 (CKB address format), full format with secp256k1/blake160 lock
RFC_ADDRESS = (
    "ckb1qzda0cr08m85hc8jlnfp3zer7xulejywt49kt2rr0vthywaa50xwsqdnnw7qkdnnclfkg59uzn8umtfd2kwxceqxwquc4"
)
SECP_CODE_HASH = "0x9bd7e06f3ecf4be0f2fcd2188b23f1b9fcc88e5d4b65a8637b17723bbda3cce8"
RFC_ARGS = "0xb39bbc0b3673c7d36450bc14cfcdad2d559c6c64"


class AddressTest(unittest.TestCase):
    def test_decode_rfc_vector(self):
        decoded = ckb_rpc.decode_address(RFC_ADDRESS)
        self.assertEqual(decoded["code_hash"], SECP_CODE_HASH)
        self.assertEqual(decoded["hash_type"], "type")
        self.assertEqual(decoded["args"], RFC_ARGS)
        self.assertEqual(decoded["network"], "mainnet")

    def test_encode_matches_rfc_vector(self):
        self.assertEqual(ckb_rpc.encode_address(SECP_CODE_HASH, "type", RFC_ARGS, "ckb"), RFC_ADDRESS)

    def test_roundtrip_testnet(self):
        addr = ckb_rpc.encode_address(SECP_CODE_HASH, "type", RFC_ARGS, "ckt")
        self.assertTrue(addr.startswith("ckt1"))
        self.assertEqual(ckb_rpc.decode_address(addr)["args"], RFC_ARGS)

    def test_bad_checksum_rejected(self):
        broken = RFC_ADDRESS[:-1] + ("q" if RFC_ADDRESS[-1] != "q" else "p")
        with self.assertRaises(ValueError):
            ckb_rpc.decode_address(broken)

    def test_non_ckb_prefix_rejected(self):
        with self.assertRaises(ValueError):
            ckb_rpc.decode_address("bc1qw508d6qejxtdg4y5r3zarvary0c5xw7kv8f3t4")


class FormatTest(unittest.TestCase):
    def test_shannons_to_ckb(self):
        self.assertEqual(ckb_rpc.shannons_to_ckb(61 * 10**8), "61 CKB")
        self.assertEqual(ckb_rpc.shannons_to_ckb(12_345_678_900_000_000), "123,456,789 CKB")
        self.assertEqual(ckb_rpc.shannons_to_ckb(150_000_000), "1.5 CKB")

    def test_parse_epoch(self):
        # number=1, index=2, length=1800
        packed = (1800 << 40) | (2 << 24) | 1
        self.assertEqual(ckb_rpc.parse_epoch(hex(packed)), "1 (2/1800)")


if __name__ == "__main__":
    unittest.main()
