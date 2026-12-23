
# Eshopbox Backend Engineering Test
## Thread-Safe Rate Limiter

### Overview

A thread-safe rate limiter that controls the number
of successful requests allowed per second.

The maximum request limit (N) is configurable.

### Implementation

Implemented using Python 3 with:

- threading.Lock for thread synchronization.
- time.monotonic_ns() for monotonic time measurement.
- Fixed-window algorithm for request counting.

### Thread Safety

The implementation uses a shared threading.Lock
to protect the request counter and current time window.

The following operations happen inside the same
critical section:

1. Determine the current time window.
2. Reset the request counter if a new window begins.
3. Check whether the request limit has been reached.
4. Increment the counter if the request is allowed.

This prevents race conditions when multiple threads
call allow_request() simultaneously.

### Complexity

- Time Complexity: O(1) per request.
- Space Complexity: O(1).

### Testing

Run the test suite:

    python -m unittest -v

The tests cover:

- Requests within the configured limit.
- Requests exceeding the configured limit.
- Time-window reset.
- Concurrent requests.
- Invalid configurations.

### Assumptions and Trade-offs

1. The limiter uses fixed one-second windows,
   anchored to its initialization time.
2. All threads share one RateLimiter instance.
3. The implementation is process-local.
4. Multiple application instances would require
   distributed coordination, such as Redis.

### Running the application

    python main.py

### Running tests

    python -m unittest -v
