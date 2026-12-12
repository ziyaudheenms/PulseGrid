"use client"

import { useEffect } from "react"
import { useAuth } from "@clerk/nextjs"
import { ArrowUpRight, Plus } from "lucide-react"
import Link from "next/link"

import { Navbar } from "@/components/navbar"
import { listTheSources } from "@/features/sourceSlice"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"

export default function SourceListPage() {
  const { getToken } = useAuth()
  const dispatch = useAppDispatch()
  const { sources, isLoading } = useAppSelector((state) => state.source)

  useEffect(() => {
    let cancelled = false

    async function loadSources() {
      const token = await getToken()
      if (!cancelled && token) {
        dispatch(listTheSources({ token }))
      }
    }

    void loadSources()
    return () => {
      cancelled = true
    }
  }, [dispatch, getToken])

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />

      <main className="mx-auto max-w-360 px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="mb-3 text-xs font-medium">
          <ol className="flex items-center gap-2">
            <li>
              <Link
                href="/dashboard"
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                Dashboard
              </Link>
            </li>
            <li aria-hidden="true" className="text-border">
              /
            </li>
            <li>
              <Link
                href="/sources"
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                Sources
              </Link>
            </li>
            <li aria-hidden="true" className="text-border">
              /
            </li>
            <li aria-current="page">Directory</li>
          </ol>
        </nav>

        <div className="mb-6 flex flex-col justify-between gap-4 border-b border-border pb-5 sm:flex-row sm:items-end">
          <div>
            <h1 className="font-heading text-2xl font-semibold tracking-tight">
              Source directory
            </h1>
            <p className="mt-1 text-sm text-muted-foreground">
              Browse the feeds configured for your workspace.
            </p>
          </div>
          <Link
            href="/sources"
            className="inline-flex h-10 items-center justify-center gap-2 rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
          >
            <Plus className="size-4" />
            Add a source
          </Link>
        </div>

        <section aria-label="Configured sources">
          {isLoading ? (
            <p className="py-10 text-center text-sm text-muted-foreground">
              Loading sources...
            </p>
          ) : sources.length === 0 ? (
            <div className="border-y border-border py-12 text-center">
              <h2 className="font-heading text-base font-semibold">
                No sources found
              </h2>
              <p className="mt-1 text-sm text-muted-foreground">
                Add a source to start building your directory.
              </p>
            </div>
          ) : (
            <div className="divide-y divide-border border-y border-border">
              {sources.map((source, index) => (
                <article
                  key={source._id ?? `${source.source_url}-${index}`}
                  className="group flex flex-col gap-3 py-5 transition-colors hover:bg-card/70 sm:flex-row sm:items-center sm:justify-between sm:px-4"
                >
                  <div className="min-w-0">
                    <div className="flex flex-wrap items-center gap-2">
                      <h2 className="truncate font-heading text-base font-semibold">
                        {source.source_name}
                      </h2>
                      <span className="rounded-full border border-border px-2 py-0.5 text-[11px] text-muted-foreground">
                        {source.source_scope}
                      </span>
                    </div>
                    <a
                      href={source.source_url}
                      target="_blank"
                      rel="noreferrer"
                      className="mt-1 inline-flex max-w-full items-center gap-1 text-sm text-muted-foreground transition-colors hover:text-primary"
                    >
                      <span className="truncate">{source.source_url}</span>
                      <ArrowUpRight className="size-3.5 shrink-0" />
                    </a>
                  </div>
                  <div className="flex flex-wrap gap-x-6 gap-y-2 text-xs text-muted-foreground">
                    <span>
                      <span className="mr-1 text-muted-foreground/70">Type</span>
                      {source.source_type}
                    </span>
                    <span>
                      <span className="mr-1 text-muted-foreground/70">
                        Nationality
                      </span>
                      {source.nationality}
                    </span>
                  </div>
                </article>
              ))}
            </div>
          )}
        </section>
      </main>
    </div>
  )
}