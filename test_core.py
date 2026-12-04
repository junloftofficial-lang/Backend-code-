# Run: python test_core.py   (no extra packages needed)
import time
import core

assert core.validate_url("https://www.tiktok.com/@u/video/123")
assert core.validate_url("https://vm.tiktok.com/ZMabc/")
for bad in ["http://tiktok.com/@u/video/1", "https://evil.com/@u", "https://tiktok.com.evil.com/x",
            "https://user:p@tiktok.com/x", "https://tiktok.com:444/x", "https://tiktok.com/", None, "x" * 400]:
    assert core.validate_url(bad) is None, bad

tok = core.sign_url("s3cret", "https://cdn.example.com/a.mp4")
assert core.verify_token("s3cret", tok) == "https://cdn.example.com/a.mp4"
assert core.verify_token("other", tok) is None
assert core.verify_token("s3cret", tok + "x") is None
assert core.verify_token("s3cret", core.sign_url("s3cret", "https://a/b", ttl=-5)) is None
assert core.verify_token("s3cret", core.sign_url("s3cret", "http://a/b")) is None
assert core.verify_token("s3cret", "garbage") is None

assert not core.is_public_https("http://example.com/x")
assert not core.is_public_https("https://127.0.0.1/x")
assert not core.is_public_https("https://localhost/x")
assert not core.is_public_https("https://169.254.169.254/latest")

ok = {"code": 0, "msg": "success", "data": {"title": "T", "cover": "https://c/x.jpg",
      "play": "https://c/sd.mp4", "wmplay": "https://c/wm.mp4", "hdplay": "/video/hd.mp4"}}
r = core.normalize_tikwm(ok)
assert [f["label"] for f in r["formats"]] == ["HD", "SD"], r
assert r["formats"][0]["url"] == "https://www.tikwm.com/video/hd.mp4"
assert all("wm.mp4" not in f["url"] for f in r["formats"])
for bad, why in [({"code": -1, "msg": "Url parsing is failed"}, None),
                 ({"code": 0, "data": {"images": ["a"], "play": "https://x"}}, "photo"),
                 ({"code": 0, "data": {"play": "http://insecure"}}, None)]:
    try:
        core.normalize_tikwm(bad); raise SystemExit("should fail")
    except core.NoFiles as e:
        assert why is None or str(e) == why

g = core.normalize_generic({"title": "a", "thumbnail": "https://t", "formats": [{"height": 720, "url": "https://a"}, {"height": 360, "url": "https://b"}, {"height": 1, "url": "http://c"}]})
assert [f["height"] for f in g["formats"]] == [360, 720]

rl = core.RateLimiter(3, 60)
assert [rl.allow("ip", now=1000 + i) for i in range(5)] == [True, True, True, False, False]
assert rl.allow("ip", now=1100)
print("all core tests passed")
