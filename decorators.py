import time
from datetime import datetime
from functools import wraps


def log_operation(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        try:
            with open("activity.log", "a") as f:
                now = datetime.now().strftime("%Y-%m-%d %H:%M:%S")
                f.write(f"{now} - {func.__name__} executed\n")
        except OSError as e:
            print("Could not write to log file:", e)
        return func(*args, **kwargs)
    return wrapper


def admin_required(func):
    @wraps(func)
    def wrapper(self, *args, **kwargs):
        if not self.is_admin:
            print("Access Denied! Admin login required.")
            return None
        return func(self, *args, **kwargs)
    return wrapper


def measure_time(func):
    @wraps(func)
    def wrapper(*args, **kwargs):
        start = time.perf_counter()
        result = func(*args, **kwargs)
        elapsed = time.perf_counter() - start
        print(f"Execution time: {elapsed:.6f} seconds")
        return result
    return wrapper


def max_attempts(limit=3):
    def decorator(func):
        attempts = {}

        @wraps(func)
        def wrapper(*args, **kwargs):
            key = args[0] if args else None
            used = attempts.get(key, 0)

            if used >= limit:
                print(f"Maximum attempts ({limit}) reached for {func.__name__}.")
                return None

            attempts[key] = used + 1
            result = func(*args, **kwargs)

            if result is True:
                attempts[key] = 0
            return result

        return wrapper
    return decorator
