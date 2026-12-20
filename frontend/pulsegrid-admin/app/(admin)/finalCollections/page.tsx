"use client"

import React, { useEffect, useRef, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import { Layers } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"

import { Navbar } from "@/components/navbar"
import {
  listTheFinalCollections
} from "@/features/finalCollection"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"
import { useWindowVirtualizer } from "@tanstack/react-virtual"

function formatScore(value: number | undefined) {
    return typeof value === "number" && Number.isFinite(value)
        ? value.toFixed(2)
        : "—"
}

function formatDate(value: string | undefined) {
    if (!value) return "—"

    const date = new Date(value)
    return Number.isNaN(date.getTime())
        ? "—"
        : date.toLocaleDateString(undefined, {
            year: "numeric",
            month: "short",
            day: "numeric",
        })
}

export default function FinalCollectionsPage() {
  const router = useRouter()

  const listRef = useRef<HTMLDivElement | null>(null)
  const lastrowRef = useRef<HTMLDivElement | null>(null)
  const [scrollMargin, setScrollMargin] = useState(0)
  const isExecuting = useRef<boolean>(false)

  const { getToken } = useAuth()
  const { finalCollections, isLoading, reached_end } = useAppSelector((state) => state.finalCollection)
  const dispatch = useAppDispatch()

  const getTheFinalCollections = async () => {

    if (isExecuting.current || reached_end) return   //used to prevent the double triggering 
    isExecuting.current = true
    try {
      const clerkJwtToken = await getToken()
      dispatch(
        listTheFinalCollections({
          token: clerkJwtToken || "",
        })
      )
    }
    finally {
      isExecuting.current = false
    }
  }

  

  useEffect(() => {
    const updateScrollMargin = () => {
      if (!listRef.current) return
      setScrollMargin(listRef.current.getBoundingClientRect().top + window.scrollY)
    }

    updateScrollMargin()
    window.addEventListener("resize", updateScrollMargin)
    return () => window.removeEventListener("resize", updateScrollMargin)
  }, [])

  useEffect(() => {
    const lastRow = lastrowRef.current //taking out the last row

    //if we dont have the last row , or if the function is loading or if we have reached the end of the list
    if (!lastRow || isLoading || reached_end) return

    const observer = new IntersectionObserver(
      (entries) => {
        const entry = entries[0]
        if (entry.isIntersecting && !isExecuting.current && !reached_end) {
          // if the entry is intersecting ---> the target DOM element has appeared in the viewport
          getTheFinalCollections()
        }
      },
      {
        root: null,
        rootMargin: "200px 0px", // posititve margin expands the root more in that ways, so that the root expands
        threshold: 0.3,
      }
    )


    observer.observe(lastRow)
    return () => observer.disconnect()

  }, [finalCollections.length, isLoading, reached_end])


  const rowVirtualizer = useWindowVirtualizer({
    count: finalCollections.length,
    estimateSize: () => 96,
    overscan: 5,
    scrollMargin,
  })
  
  const virtualItems = rowVirtualizer.getVirtualItems()
  

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />

      <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-3">
          <ol className="flex items-center gap-2 text-xs font-medium">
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
            <li aria-current="page">Final collections</li>
          </ol>
        </nav>

        <section className="dashboard-reveal mb-7 flex flex-col justify-between gap-5 border-b border-border pb-6 sm:flex-row sm:items-end">
          <div>
            <div className="mb-3 inline-flex items-center gap-2 text-xs font-semibold text-primary">
              <span className="size-2 rounded-full bg-primary" />
              Completed stories
            </div>
            <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">
              Final collections
            </h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">
              Browse completed story summaries and their contributing articles.
            </p>
          </div>
          <div className="flex flex-col gap-2">
          
           <div className="inline-flex h-10 w-fit shrink-0 items-center gap-2 rounded-md border border-border bg-card px-3 text-sm text-muted-foreground">
            <Layers className="size-4 text-primary" />
            Total No: {finalCollections.length}
          </div>
          </div>
          
        </section>

        <section aria-label="Final collection results">
          <div ref={listRef} className="w-full overflow-x-auto text-sm">
            <div className="min-w-[980px]" role="table" aria-label="Final collections">
              <div
                role="row"
                className="grid grid-cols-[32%_16%_8%_8%_20%_16%] text-xs font-semibold uppercase tracking-wide text-muted-foreground"
              >
                <div role="columnheader" className="py-2.5 pr-5 pl-0">Collection</div>
                <div role="columnheader" className="px-4 py-2.5">Category</div>
                <div role="columnheader" className="px-4 py-2.5 text-right">Articles</div>
                <div role="columnheader" className="px-4 py-2.5 text-right">Score</div>
                <div role="columnheader" className="px-4 py-2.5">Quality / popularity</div>
                <div role="columnheader" className="py-2.5 pr-0 pl-5 text-right">Created</div>
              </div>
              <div
                role="rowgroup"
                ref={listRef}
                className="relative divide-y divide-border"
                style={{ height: `${rowVirtualizer.getTotalSize()}px` }}
              >
                {virtualItems.map((virtualRow) => {
                  const collection = finalCollections[virtualRow.index]

                  return (
                    <div
                      key={collection.id}
                      ref={(node) => {
                        rowVirtualizer.measureElement(node)
                      }}
                      role="row"
                      data-index={virtualRow.index}
                      onClick={(event) => {
                        if (event.target instanceof Element && event.target.closest("a")) return
                        router.push(`/finalCollections/${collection.cluster_id}`)
                      }}
                      className="collection-row-reveal absolute grid w-full cursor-pointer grid-cols-[32%_16%_8%_8%_20%_16%] items-start transition-colors hover:bg-muted/20"
                      style={{
                        transform: `translateY(${virtualRow.start - scrollMargin}px)`,
                        animationDelay: `${virtualRow.index * 20}ms`,
                      }}
                    >
                      <div role="cell" className="max-w-[34rem] pt-3 pr-5 pb-5 pl-0">
                        <div className="mb-1 flex items-center gap-2">
                          <Link
                            href={`/finalCollections/${collection.id}`}
                            className="font-heading font-semibold transition-colors hover:text-primary"
                            onClick={(event) => event.stopPropagation()}
                          >
                            {collection.collection_title}
                          </Link>
                        </div>
                        <p className="line-clamp-2 text-sm leading-5 text-muted-foreground">
                          {collection.unified_summary || "No summary available."}
                        </p>
                      </div>
                      <div role="cell" className="whitespace-nowrap px-4 pt-3 pb-5">
                        <span className="inline-flex rounded-full border border-border bg-background px-2.5 py-1 text-xs font-medium">
                          {collection.category}
                        </span>
                      </div>
                      <div role="cell" className="whitespace-nowrap px-4 pt-3 pb-5 text-right tabular-nums">
                        {collection.article_no}
                      </div>
                      <div role="cell" className="whitespace-nowrap px-4 pt-3 pb-5 text-right">
                        <span className="font-semibold tabular-nums">
                          {formatScore(collection.final_collection_score)}
                        </span>
                      </div>
                      <div role="cell" className="whitespace-nowrap px-4 pt-3 pb-5 text-xs text-muted-foreground">
                        <span className="block">
                          Quality <span className="font-medium text-foreground">{formatScore(collection.quality_factor)}</span>
                        </span>
                        <span className="mt-1 block">
                          Popularity <span className="font-medium text-foreground">{formatScore(collection.popularity_factor)}</span>
                        </span>
                      </div>
                      <div role="cell" className="whitespace-nowrap pt-3 pr-0 pb-5 pl-5 text-right text-xs text-muted-foreground">
                        {formatDate(collection.created_at)}
                      </div>
                    </div>
                  )
                })}
              </div>
              <div ref={lastrowRef} className="h-1 w-full bg-transparent" />
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}
