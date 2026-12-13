import json
import unittest

from count import report


def manifest(*tensors):
    return json.dumps({"tensors": dict(tensors)}).encode()


def f32(offset, *shape):
    return {"offset": offset, "shape": list(shape), "dtype": "f32"}


class CounterTests(unittest.TestCase):
    def test_order_independent_and_grouped(self):
        result = report(manifest(("head.bias", f32(24,3)), ("tok.weight",f32(0,3,2)),
                                 ("other.weight",f32(36))))
        self.assertEqual((result["tensors"],result["values"],result["weight_bytes"]),(3,10,40))
        self.assertEqual(result["groups"]["token_embedding"],6)
        self.assertEqual(result["groups"]["output"],3)
        self.assertEqual(result["groups"]["other"],1)

    def test_rejects_overlap_and_gap(self):
        for offset in (20,28):
            with self.subTest(offset=offset), self.assertRaisesRegex(ValueError,"expected byte offset 24"):
                report(manifest(("tok.weight",f32(0,3,2)),("head.bias",f32(offset,3))))

    def test_rejects_wrong_shape(self):
        for dim in (0,False,-3,3.0):
            with self.subTest(dim=dim), self.assertRaisesRegex(ValueError,"invalid shape"):
                report(manifest(("x",f32(0,dim))))

    def test_rejects_unsupported_dtype(self):
        with self.assertRaisesRegex(ValueError,"only float32"):
            report(manifest(("weights",dict(f32(0,3),dtype="f16"))))

    def test_rejects_duplicate_json_key(self):
        with self.assertRaisesRegex(ValueError,"duplicate JSON key"):
            report(b'{"tensors":{"bad":1,"bad":2}}')


if __name__ == "__main__":
    unittest.main()
