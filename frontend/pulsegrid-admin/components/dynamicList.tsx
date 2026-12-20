'use client'

import Link from "next/link"
import { useEffect, useRef } from "react"
import { useVirtualizer } from "@tanstack/react-virtual"
import { useRouter } from "next/navigation"
import { FinalCollectionListItem } from "@/types/finalCollections"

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

export function DynamicList({
    items,
    isLoading,
    reached_end,
    isExecuting,
    triggeringFunction,
}: {
    items: FinalCollectionListItem[]
    isLoading: boolean
    reached_end: boolean
    isExecuting: boolean
    triggeringFunction: () => void
}) {
    const router = useRouter()
    const lastrowRef = useRef<HTMLDivElement | null>(null)
    const parentRef = useRef<HTMLDivElement | null>(null)

    useEffect(() => {
        const lastRow = lastrowRef.current
        if (!lastRow || isLoading || reached_end) return

        const observer = new IntersectionObserver(
            (entries) => {
                const entry = entries[0]
                if (entry.isIntersecting && !isExecuting && !reached_end) {
                    triggeringFunction()
                }
            },
            {
                root: parentRef.current,
                rootMargin: "200px 0px",
                threshold: 0.3,
            }
        )

        observer.observe(lastRow)
        return () => observer.disconnect()
    }, [items.length, isLoading, reached_end, isExecuting, triggeringFunction])

    const rowVirtualizer = useVirtualizer({
        count: items.length,
        getScrollElement: () => parentRef.current,
        estimateSize: () => 96.5,
        overscan: 5,
    })

    const virtualItems = rowVirtualizer.getVirtualItems()

    useEffect(() => {
        if (parentRef.current) {
            parentRef.current.scrollLeft = 0
        }
    }, [])

    return (
        <section aria-label="Final collection results">
            <div
                ref={parentRef}
                dir="ltr"
                onScroll={(event) => {
                    if (event.currentTarget.scrollLeft !== 0) {
                        event.currentTarget.scrollLeft = 0
                    }
                }}
                className="h-[600px] w-full overflow-x-hidden overflow-y-auto text-sm [-ms-overflow-style:none] [scrollbar-width:none] [&::-webkit-scrollbar]:hidden"
            >
                <div className="w-full" role="table" aria-label="Final collections">
                    <div
                        role="row"
                        className="grid grid-cols-[minmax(0,1fr)_112px] border-b border-border bg-muted/30 text-xs font-semibold uppercase tracking-wide text-muted-foreground md:grid-cols-[32%_16%_8%_8%_20%_16%]"
                    >
                        <div role="columnheader" className="py-2.5 pr-5 pl-0">Collection</div>
                        <div role="columnheader" className="py-2.5 pr-2 text-right md:px-4 md:text-left">Category</div>
                        <div role="columnheader" className="hidden px-4 py-2.5 text-right md:block">Articles</div>
                        <div role="columnheader" className="hidden px-4 py-2.5 text-right md:block">Score</div>
                        <div role="columnheader" className="hidden px-4 py-2.5 md:block">Quality / popularity</div>
                        <div role="columnheader" className="hidden py-2.5 pr-0 pl-5 text-right md:block">Created</div>
                    </div>

                    <div
                        role="rowgroup"
                        className="relative w-full"
                        style={{ height: `${rowVirtualizer.getTotalSize()}px` }}
                    >
                        {virtualItems.map((virtualRow) => {
                            const item = items[virtualRow.index]
                            const isLastRow = virtualRow.index === items.length - 1

                            return (
                                <div
                                    key={item.id}
                                    ref={isLastRow ? lastrowRef : null}
                                    role="row"
                                    onClick={(event) => {
                                        if (event.target instanceof Element && event.target.closest("a")) return
                                        router.push(`/finalCollections/${item.cluster_id}`)
                                    }}
                                    className="collection-row-reveal absolute left-0 grid w-full cursor-pointer grid-cols-[minmax(0,1fr)_112px] items-start border-b border-border transition-colors hover:bg-muted/20 md:grid-cols-[32%_16%_8%_8%_20%_16%]"
                                    style={{
                                        height: `${virtualRow.size}px`,
                                        transform: `translateY(${virtualRow.start}px)`,
                                        animationDelay: `${virtualRow.index * 20}ms`,
                                    }}
                                >
                                    <div role="cell" className="max-w-[34rem] pt-3 pr-5 pb-5 pl-0">
                                        <div className="mb-1 flex items-center gap-2">
                                            <Link
                                                href={`/finalCollections/${item.id}`}
                                                className="font-heading font-semibold transition-colors hover:text-primary"
                                                onClick={(event) => event.stopPropagation()}
                                            >
                                                {item.collection_title}
                                            </Link>
                                        </div>
                                        <p className="line-clamp-2 text-sm leading-5 text-muted-foreground">
                                            {item.unified_summary || "No summary available."}
                                        </p>
                                    </div>
                                    <div role="cell" className="flex justify-end whitespace-nowrap px-2 pt-3 pb-5 md:justify-start md:px-4">
                                        <span className="inline-flex rounded-full border border-border bg-background px-2.5 py-1 text-xs font-medium">
                                            {item.category}
                                        </span>
                                    </div>
                                    <div role="cell" className="hidden whitespace-nowrap px-4 pt-3 pb-5 text-right tabular-nums md:block">
                                        {item.article_no}
                                    </div>
                                    <div role="cell" className="hidden whitespace-nowrap px-4 pt-3 pb-5 text-right md:block">
                                        <span className="font-semibold tabular-nums">
                                            {formatScore(item.final_collection_score)}
                                        </span>
                                    </div>
                                    <div role="cell" className="hidden whitespace-nowrap px-4 pt-3 pb-5 text-xs text-muted-foreground md:block">
                                        <span className="block">
                                            Quality <span className="font-medium text-foreground">{formatScore(item.quality_factor)}</span>
                                        </span>
                                        <span className="mt-1 block">
                                            Popularity <span className="font-medium text-foreground">{formatScore(item.popularity_factor)}</span>
                                        </span>
                                    </div>
                                    <div role="cell" className="hidden whitespace-nowrap pt-3 pr-0 pb-5 pl-5 text-right text-xs text-muted-foreground md:block">
                                        {formatDate(item.created_at)}
                                    </div>
                                </div>
                            )
                        })}
                    </div>
                </div>
            </div>
        </section>
    )
}
