import { redis } from "@/lib/redis"

const SCOPES_CACHE_KEY = "pulsegrid:scopes:all"

type Scope = {
  name: string
  main_color: string
  icon_name: string
}

function extractScopes(cached: unknown): Scope[] {
  if (Array.isArray(cached)) {
    return cached.flatMap((scope) => {
      if (typeof scope === "string") {
        return [{ name: scope, main_color: "#6366f1", icon_name: "Globe" }]
      }
      if (typeof scope === "object" && scope !== null && typeof (scope as Scope).name === "string") {
        return [scope as Scope]
      }
      return []
    })
  }

  if (typeof cached === "string") {
    try {
      return extractScopes(JSON.parse(cached))
    } catch {
      return []
    }
  }

  if (cached && typeof cached === "object" && "data" in cached) {
    const data = (cached as { data?: unknown }).data
    if (Array.isArray(data)) return extractScopes(data)
  }

  return []
}

export async function GET() {
  const cached = await redis.get(SCOPES_CACHE_KEY)
  const scopes = extractScopes(cached)

  return Response.json({
    status_code: 200,
    message: "Successfully retrieved scopes",
    data: scopes,
  })
}
