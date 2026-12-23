
import time
import threading
from typing import Callable


class RateLimiter:
    """
    Thread-safe fixed-window rate limiter.

    Allows at most N requests in each one-second
    window shared by all threads.
    """

    NANOSECONDS_PER_SECOND = 1_000_000_000

    def __init__(
        self,
        max_requests: int,
        clock: Callable[[], int] = time.monotonic_ns
    ):
        if not isinstance(max_requests, int) or isinstance(max_requests, bool):
            raise TypeError("max_requests must be an integer")

        if max_requests <= 0:
            raise ValueError("max_requests must be greater than zero")

        self.max_requests = max_requests
        self.clock = clock

        self.start_time = self.clock()
        self.current_window = 0
        self.request_count = 0

        # Protect shared state from concurrent access
        self.lock = threading.Lock()

    def allow_request(self) -> bool:
        """
        Returns True if the request is allowed,
        otherwise returns False.
        """

        with self.lock:

            elapsed_time = self.clock() - self.start_time

            current_window = (
                elapsed_time // self.NANOSECONDS_PER_SECOND
            )

            # Reset counter when a new window begins
            if current_window != self.current_window:
                self.current_window = current_window
                self.request_count = 0

            # Check configured request limit
            if self.request_count >= self.max_requests:
                return False

            # Increment only for successful requests
            self.request_count += 1

            return True
