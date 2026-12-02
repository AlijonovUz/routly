import fnmatch
import sys
import pytest

from routly import Request, RoutlyApp
from routly.conf import settings
from routly.decorators import rate_limit
from routly.middleware.ratelimit import RateLimitMiddleware, SlidingWindowLimiter
from routly.middleware.session import SessionMiddleware
from routly.stores import (
    RedisRateLimitStore,
    RedisSessionStore,
    StoreResolver,
    resolve_redis_client,
    resolve_store,
)
from routly.testing import TestClient


class FakePipeline:
    def __init__(self, client):
        self.client = client
        self.ops = []

    def zremrangebyscore(self, key, min_score, max_score):
        self.ops.append(("zremrangebyscore", (key, min_score, max_score)))
        return self

    def zcard(self, key):
        self.ops.append(("zcard", (key,)))
        return self

    def zadd(self, key, mapping):
        self.ops.append(("zadd", (key, mapping)))
        return self

    def expire(self, key, ttl):
        self.ops.append(("expire", (key, ttl)))
        return self

    def execute(self):
        results = []
        for method_name, args in self.ops:
            results.append(getattr(self.client, method_name)(*args))
        return results


class FakeRedisClient:
    def __init__(self):
        self.kv = {}
        self.zsets = {}
        self.ttls = {}

    def pipeline(self):
        return FakePipeline(self)

    def get(self, key):
        return self.kv.get(key)

    def setex(self, key, ttl, value):
        self.kv[key] = value.encode("utf-8") if isinstance(value, str) else value
        self.ttls[key] = ttl

    def delete(self, *keys):
        removed = 0
        for key in keys:
            if key in self.kv:
                del self.kv[key]
                removed += 1
            if key in self.zsets:
                del self.zsets[key]
                removed += 1
            self.ttls.pop(key, None)
        return removed

    def keys(self, pattern):
        all_keys = set(self.kv.keys()) | set(self.zsets.keys())
        return [key for key in all_keys if fnmatch.fnmatch(key, pattern)]

    def zremrangebyscore(self, key, min_score, max_score):
        bucket = self.zsets.setdefault(key, {})
        low = float("-inf") if min_score == "-inf" else float(min_score)
        high = float(max_score)
        to_remove = [m for m, score in bucket.items() if low <= score <= high]
        for member in to_remove:
            del bucket[member]
        return len(to_remove)

    def zcard(self, key):
        return len(self.zsets.get(key, {}))

    def zadd(self, key, mapping):
        bucket = self.zsets.setdefault(key, {})
        for member, score in mapping.items():
            bucket[member] = float(score)
        return len(mapping)

    def zrange(self, key, start, stop, withscores=False):
        items = sorted(self.zsets.get(key, {}).items(), key=lambda pair: pair[1])
        end = None if stop == -1 else stop + 1
        sliced = items[start:end]
        return sliced if withscores else [pair[0] for pair in sliced]

    def expire(self, key, ttl):
        self.ttls[key] = ttl
        return True


def test_resolve_redis_client_and_store_resolver(monkeypatch):
    fake = FakeRedisClient()
    assert resolve_redis_client(client=fake) is fake

    monkeypatch.setitem(sys.modules, "redis", None)
    with pytest.raises(ImportError, match="pip install redis"):
        resolve_redis_client()

    resolved_from_path = resolve_store(
        "routly.middleware.ratelimit.SlidingWindowLimiter"
    )
    assert isinstance(resolved_from_path, SlidingWindowLimiter)

    resolved_from_cls = resolve_store(SlidingWindowLimiter)
    assert isinstance(resolved_from_cls, SlidingWindowLimiter)

    resolver = StoreResolver("RATE_LIMIT_STORE")
    default_store = SlidingWindowLimiter()
    assert resolver.get(default_store) is default_store


def test_redis_ratelimit_store_sliding_window_and_multi_worker_sharing(monkeypatch):
    fake = FakeRedisClient()
    fake.kv["unrelated:key"] = b"keep"
    current_time = [1000.0]
    monkeypatch.setattr("routly.stores.redis.time.time", lambda: current_time[0])

    store = RedisRateLimitStore(client=fake, prefix="rl:")

    rem1, retry1 = store.check("client-1", max_requests=2, window=10)
    rem2, retry2 = store.check("client-1", max_requests=2, window=10)
    rem3, retry3 = store.check("client-1", max_requests=2, window=10)

    assert (rem1, retry1) == (1, None)
    assert (rem2, retry2) == (0, None)
    assert rem3 == 0 and retry3 == 10

    current_time[0] = 1011.0
    rem4, retry4 = store.check("client-1", max_requests=2, window=10)
    assert (rem4, retry4) == (1, None)

    store.reset()
    assert fake.keys("rl:*") == []
    assert fake.get("unrelated:key") == b"keep"

    orig_store = getattr(settings, "RATE_LIMIT_STORE", None)
    orig_req = settings.RATE_LIMIT_REQUESTS
    orig_win = settings.RATE_LIMIT_WINDOW
    try:
        settings.RATE_LIMIT_STORE = store
        settings.RATE_LIMIT_REQUESTS = 2
        settings.RATE_LIMIT_WINDOW = 60

        worker_one = RoutlyApp()
        worker_one.add_middleware(RateLimitMiddleware)
        worker_two = RoutlyApp()
        worker_two.add_middleware(RateLimitMiddleware)

        @worker_one.get("/api/ping")
        def ping_one(request):
            return {"worker": 1}

        @worker_two.get("/api/ping")
        def ping_two(request):
            return {"worker": 2}

        assert TestClient(worker_one).get("/api/ping").status_code == 200
        assert TestClient(worker_two).get("/api/ping").status_code == 200
        blocked = TestClient(worker_one).get("/api/ping")
        assert blocked.status_code == 429
    finally:
        settings.RATE_LIMIT_STORE = orig_store
        settings.RATE_LIMIT_REQUESTS = orig_req
        settings.RATE_LIMIT_WINDOW = orig_win


def test_rate_limit_decorator_supports_shared_store():
    fake = FakeRedisClient()
    shared_store = RedisRateLimitStore(client=fake, prefix="dec:")

    app = RoutlyApp()

    @app.get("/limited")
    @rate_limit(requests=1, window=30, scope="shared", store=shared_store)
    def limited_view(request):
        return {"ok": True}

    client = TestClient(app)
    assert client.get("/limited").status_code == 200
    assert client.get("/limited").status_code == 429


def test_redis_session_store_handles_missing_and_invalid_json():
    fake = FakeRedisClient()
    session_store = RedisSessionStore(client=fake, prefix="sess:")

    session_store.save("bad-json", {}, 60)
    fake.kv["sess:corrupt"] = b"{bad"
    fake.kv["sess:notdict"] = b"[1, 2]"
    assert session_store.load("missing") == {}
    assert session_store.load("corrupt") == {}
    assert session_store.load("notdict") == {}


def test_redis_session_store_with_session_middleware():
    fake = FakeRedisClient()
    session_store = RedisSessionStore(client=fake, prefix="sess:")

    orig_store = getattr(settings, "SESSION_STORE", None)
    try:
        settings.SESSION_STORE = session_store

        worker_one = RoutlyApp()
        worker_one.add_middleware(SessionMiddleware)
        worker_two = RoutlyApp()
        worker_two.add_middleware(SessionMiddleware)

        large_payload = "x" * 5000

        @worker_one.post("/login")
        def login(request: Request):
            request.session["user_id"] = 99
            request.session["blob"] = large_payload
            return {"logged_in": True}

        @worker_two.get("/me")
        def me(request: Request):
            return {
                "user_id": request.session.get("user_id"),
                "blob_len": len(request.session.get("blob", "")),
            }

        @worker_two.post("/logout")
        def logout(request: Request):
            request.session.clear()
            return {"logged_out": True}

        c1 = TestClient(worker_one)
        login_res = c1.post("/login")
        assert login_res.status_code == 200
        cookie_val = c1.cookies["session"]
        assert len(cookie_val) < 200
        assert len(fake.keys("sess:*")) == 1

        c2 = TestClient(worker_two)
        c2.cookies["session"] = cookie_val
        me_res = c2.get("/me")
        assert me_res.json == {"user_id": 99, "blob_len": 5000}

        tampered = TestClient(worker_two).get(
            "/me", cookies={"session": cookie_val[:-4] + "0000"}
        )
        assert tampered.json == {"user_id": None, "blob_len": 0}

        logout_res = c2.post("/logout")
        assert logout_res.status_code == 200
        assert "session" not in c2.cookies
        assert fake.keys("sess:*") == []
    finally:
        settings.SESSION_STORE = orig_store
