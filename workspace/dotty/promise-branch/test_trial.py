import unittest
from trial import play,schedules


class HandoffTest(unittest.TestCase):
    def test_all_interleavings(self):
        orders=schedules()
        self.assertEqual(len(orders),6)
        repeated=[]
        for order in orders:
            plain=play(order)
            both_reads_before_writes=all(x.startswith("read") for x in order[:2])
            self.assertEqual(len(plain.receipts),1+both_reads_before_writes)
            if both_reads_before_writes:
                repeated.append(order)
            bundled=play(order,deduplicate=True)
            self.assertEqual(len(bundled.receipts),1)
            self.assertEqual(bundled.attempts,plain.attempts)
        self.assertEqual(len(repeated),4)

    def test_receipt_can_be_lost(self):
        order=("read A","write A","read B","write B")
        self.assertEqual(play(order,lose_first_receipt=True).receipts,("A","B"))
        safe=play(order,deduplicate=True,lose_first_receipt=True)
        self.assertEqual(safe.attempts,("A","B"))
        self.assertEqual(safe.receipts,("A",))

if __name__=="__main__":
    unittest.main()
