import time
from functools import wraps
from threading import Lock

class TTLCache:
    def __init__(self, default_ttl=300):
        self._store = {}
        self._lock = Lock()
        self.default_ttl = default_ttl

    def get(self, key):
        with self._lock:
            entry = self._store.get(key)
            if entry is None:
                return None
            if entry["expires"] < time.time():
                del self._store[key]
                return None
            return entry["value"]

    def set(self, key, value, ttl=None):
        with self._lock:
            self._store[key] = {
                "value": value,
                "expires": time.time() + (ttl or self.default_ttl),
            }

    def delete(self, key):
        with self._lock:
            self._store.pop(key, None)

    def clear(self):
        with self._lock:
            self._store.clear()

    def clear_prefix(self, prefix):
        with self._lock:
            keys = [k for k in self._store if k.startswith(prefix)]
            for k in keys:
                del self._store[k]

    def size(self):
        with self._lock:
            return len(self._store)


_cache = TTLCache(default_ttl=300)

def cached(ttl=300, prefix=None):
    def decorator(f):
        @wraps(f)
        def wrapper(*args, **kwargs):
            key_parts = [f.__name__]
            if prefix:
                key_parts.insert(0, prefix)
            key_parts.extend(str(a) for a in args)
            key_parts.extend(f"{k}={v}" for k, v in sorted(kwargs.items()))
            key = ":".join(key_parts)
            result = _cache.get(key)
            if result is not None:
                return result
            result = f(*args, **kwargs)
            _cache.set(key, result, ttl)
            return result
        return wrapper
    return decorator

def get_cache():
    return _cache

def invalidate_module(module_name):
    _cache.clear_prefix(f"module:{module_name}")
    _cache.clear_prefix("quiz:")
    _cache.clear_prefix("progress:")

def invalidate_all():
    _cache.clear()
