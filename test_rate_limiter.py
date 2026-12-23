
import unittest
import threading
from concurrent.futures import ThreadPoolExecutor

from rate_limiter import RateLimiter


class FakeClock:
    """Controllable clock for deterministic testing."""

    def __init__(self):
        self.current_time = 0

    def __call__(self):
        return self.current_time

    def advance(self, nanoseconds):
        self.current_time += nanoseconds


class TestRateLimiter(unittest.TestCase):

    def test_requests_within_limit(self):
        limiter = RateLimiter(5)

        for _ in range(5):
            self.assertTrue(limiter.allow_request())

    def test_requests_exceeding_limit(self):
        limiter = RateLimiter(3)

        results = [
            limiter.allow_request()
            for _ in range(5)
        ]

        self.assertEqual(
            results,
            [True, True, True, False, False]
        )

    def test_window_reset(self):
        clock = FakeClock()
        limiter = RateLimiter(2, clock=clock)

        self.assertTrue(limiter.allow_request())
        self.assertTrue(limiter.allow_request())
        self.assertFalse(limiter.allow_request())

        # Advance clock by one second
        clock.advance(1_000_000_000)

        self.assertTrue(limiter.allow_request())

    def test_concurrent_requests(self):
        max_requests = 100
        total_requests = 1000

        limiter = RateLimiter(max_requests)

        with ThreadPoolExecutor(max_workers=50) as executor:
            results = list(
                executor.map(
                    lambda _: limiter.allow_request(),
                    range(total_requests)
                )
            )

        allowed = sum(results)
        rejected = total_requests - allowed

        self.assertEqual(allowed, max_requests)
        self.assertEqual(rejected, total_requests - max_requests)

    def test_invalid_limit(self):
        with self.assertRaises(ValueError):
            RateLimiter(0)

        with self.assertRaises(ValueError):
            RateLimiter(-5)

        with self.assertRaises(TypeError):
            RateLimiter(2.5)

    def test_concurrent_requests_across_window_boundary(self):
        clock = FakeClock()
        limiter = RateLimiter(10, clock=clock)

        barrier = threading.Barrier(20)

        def make_request():
            barrier.wait()
            return limiter.allow_request()

        with ThreadPoolExecutor(max_workers=20) as executor:
            results = list(
                executor.map(
                    lambda _: make_request(),
                    range(20)
                )
            )

        self.assertEqual(sum(results), 10)


if __name__ == "__main__":
    unittest.main()
