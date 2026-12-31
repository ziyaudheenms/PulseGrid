import redis.asyncio as redis_asyncio

# KEYS[1] = run:{run_id}:acked
# KEYS[2] = run:{run_id}:total
# KEYS[3] = run:{run_id}:triggered
# ARGV[1] = mode: "ack" | "total"
# ARGV[2] = batch_id (when mode == "ack") or no_of_batch (when mode == "total")
# ARGV[3] = ttl_seconds (e.g. 86400)
BARRIER_LUA = """
local acked_key = KEYS[1]
local total_key = KEYS[2]
local triggered_key = KEYS[3]
local mode = ARGV[1]
local value = ARGV[2]
local ttl = tonumber(ARGV[3])

if mode == "ack" then
    redis.call("SADD", acked_key, value)
elseif mode == "total" then
    redis.call("SET", total_key, value)
else
    return 0
end

redis.call("EXPIRE", acked_key, ttl)
redis.call("EXPIRE", total_key, ttl)
redis.call("EXPIRE", triggered_key, ttl)

local total_raw = redis.call("GET", total_key)
if not total_raw then
    return 0
end

local total = tonumber(total_raw)
if not total or total <= 0 then
    return 0
end

local acked_count = redis.call("SCARD", acked_key)

if acked_count < total then
    return 0
end

-- Atomic lock: only the first caller to see acked == total wins
local already_triggered = redis.call("GET", triggered_key)
if already_triggered then
    return 0
end

redis.call("SET", triggered_key, "1", "EX", ttl)
return 1
"""


async def check_and_maybe_trigger(
    redis: redis_asyncio.Redis,
    *,
    run_id: str,
    mode: str,
    value: str | int,
    ttl_seconds: int = 86400,
) -> bool:
    if mode not in ("ack", "total"):
        raise ValueError(f"Unsupported barrier mode: {mode!r}")

    result = await redis.eval(
        BARRIER_LUA,
        3,
        f"run:{{{run_id}}}:acked",
        f"run:{{{run_id}}}:total",
        f"run:{{{run_id}}}:triggered",
        mode,
        str(value),
        str(ttl_seconds),
    )
    return int(result) == 1