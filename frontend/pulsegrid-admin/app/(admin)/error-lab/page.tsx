"use client"

import Link from "next/link"
import { useEffect, useRef, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import { Bug, RefreshCw } from "lucide-react"

import { Navbar } from "@/components/navbar"
import { Button } from "@/components/ui/button"

type PipelineError = {
  _id: string
  current_step: string
  pipeline_error: string
  source_url?: string
  object_id?: string
  article_title?: string
  is_collection_error?: boolean
}

type PipelineErrorResponse = {
  status_code: number
  message: string
  data: {
    data: PipelineError[]
    last_cursor: string | null
  }
}

export default function ErrorLabPage() {
  const { getToken } = useAuth()
  const [errors, setErrors] = useState<PipelineError[]>([])
  const [cursor, setCursor] = useState<string | null>(null)
  const [loading, setLoading] = useState(false)
  const [reachedEnd, setReachedEnd] = useState(false)
  const [error, setError] = useState("")
  const requestInFlight = useRef(false)

  const loadErrors = async (reset = false) => {
    if (requestInFlight.current || (!reset && reachedEnd)) return
    requestInFlight.current = true
    setLoading(true)
    setError("")

    try {
      const token = await getToken()
      const activeCursor = reset ? null : cursor
      const url = `${process.env.NEXT_PUBLIC_GATEWAY_URL}/api/v1/datapipeline/admin/pipeline-errors${activeCursor ? `?last_seen_id=${encodeURIComponent(activeCursor)}` : ""}`
      const response = await fetch(url, {
        headers: {
          Authorization: `Bearer ${token || ""}`,
          "Content-Type": "application/json",
        },
      })
      if (!response.ok) throw new Error(`Request failed (${response.status})`)

      const payload = (await response.json()) as PipelineErrorResponse
      const page = payload.data?.data || []
      setErrors((current) => (reset ? page : [...current, ...page]))
      setCursor(payload.data?.last_cursor || null)
      setReachedEnd(!payload.data?.last_cursor || page.length === 0)
    } catch (loadError) {
      setError(loadError instanceof Error ? loadError.message : "Unable to load pipeline errors")
    } finally {
      requestInFlight.current = false
      setLoading(false)
    }
  }

  useEffect(() => {
    const timer = window.setTimeout(() => {
      loadErrors(true)
    }, 0)
    return () => window.clearTimeout(timer)
    // eslint-disable-next-line react-hooks/exhaustive-deps
  }, [])

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />

      <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-3">
          <ol className="flex items-center gap-2 text-xs font-medium">
            <li>
              <Link href="/dashboard" className="text-muted-foreground transition-colors hover:text-foreground">
                Dashboard
              </Link>
            </li>
            <li aria-hidden="true" className="text-border">/</li>
            <li aria-current="page">Error lab</li>
          </ol>
        </nav>

        <section className="dashboard-reveal mb-7 flex flex-col justify-between gap-5 border-b border-border pb-6 sm:flex-row sm:items-end">
          <div>
            <div className="mb-3 inline-flex items-center gap-2 text-xs font-semibold text-primary">
              <Bug className="size-4" />
              Pipeline failures
            </div>
            <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">Error lab</h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">
              Review pipeline failures and trace issues to their source.
            </p>
          </div>
          <Button variant="outline" className="h-10 gap-2" onClick={() => loadErrors(true)} disabled={loading}>
            <RefreshCw className={`size-4 ${loading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
        </section>

        {error && (
          <div className="mb-4 rounded-md border border-destructive/30 bg-destructive/5 px-4 py-3 text-sm text-destructive">
            {error}
          </div>
        )}

        <section aria-label="Pipeline error results">
          <div className="w-full overflow-x-auto text-sm">
            <div className="min-w-[980px]" role="table" aria-label="Pipeline errors">
              <div role="row" className="grid grid-cols-[16%_18%_36%_30%] text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                <div role="columnheader" className="py-2.5">Step</div>
                <div role="columnheader" className="px-4 py-2.5">Article</div>
                <div role="columnheader" className="px-4 py-2.5">Error</div>
                <div role="columnheader" className="py-2.5 pl-4">Source</div>
              </div>
              <div role="rowgroup" className="divide-y divide-border">
                {errors.map((item) => (
                  <div role="row" key={item._id} className="grid grid-cols-[16%_18%_36%_30%] items-start">
                    <div role="cell" className="py-3 pr-4">
                      <span className="inline-flex rounded-full border border-border bg-background px-2.5 py-1 text-xs font-medium">
                        {item.current_step}
                      </span>
                    </div>
                    <div role="cell" className="px-4 py-3">
                      <p className="font-medium">{item.article_title || item.object_id || "—"}</p>
                      {item.is_collection_error && (
                        <span className="mt-1 block text-xs text-muted-foreground">Collection error</span>
                      )}
                    </div>
                    <div role="cell" className="px-4 py-3 leading-5 text-muted-foreground">
                      {item.pipeline_error}
                    </div>
                    <div role="cell" className="py-3 pl-4 pr-0 break-all text-xs">
                      {item.source_url ? (
                        <a href={item.source_url} target="_blank" rel="noreferrer" className="text-primary hover:underline">
                          {item.source_url}
                        </a>
                      ) : (
                        <span className="text-muted-foreground">—</span>
                      )}
                    </div>
                  </div>
                ))}
              </div>
            </div>
          </div>

          {!loading && errors.length === 0 && (
            <div className="grid min-h-72 place-items-center border-t border-border text-center">
              <div className="max-w-sm">
                <h2 className="font-heading text-base font-semibold">No pipeline errors</h2>
                <p className="mt-1 text-sm leading-6 text-muted-foreground">Captured pipeline failures will appear here.</p>
              </div>
            </div>
          )}

          {cursor && !reachedEnd && (
            <div className="flex justify-center pt-6">
              <Button variant="outline" onClick={() => loadErrors()} disabled={loading}>
                {loading ? "Loading..." : "Load more"}
              </Button>
            </div>
          )}
        </section>
      </main>
    </div>
  )
}
