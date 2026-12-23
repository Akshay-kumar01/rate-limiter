
from rate_limiter import RateLimiter


def main():
    limiter = RateLimiter(max_requests=5)

    for request_number in range(1, 11):

        if limiter.allow_request():
            print(f"Request {request_number}: ALLOWED")
        else:
            print(f"Request {request_number}: REJECTED")


if __name__ == "__main__":
    main()
