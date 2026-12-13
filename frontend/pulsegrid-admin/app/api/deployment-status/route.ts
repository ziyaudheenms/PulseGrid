import { redis } from "@/lib/redis"

export async function GET() {
  const deploymentStatus = await redis.get<string>(
    "pulsegrid:datapipeline:status",
  )

  return Response.json({ deploymentStatus })
}
