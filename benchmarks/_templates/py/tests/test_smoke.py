import unittest

from app.domain import handlers, initial_state


class Smoke(unittest.TestCase):
    def test_domain_exports(self):
        self.assertIsInstance(handlers, dict)
        self.assertIsInstance(initial_state(), dict)


if __name__ == "__main__":
    unittest.main()
