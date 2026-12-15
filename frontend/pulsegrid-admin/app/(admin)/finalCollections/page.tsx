"use client"

import React, { useEffect, useState, useRef } from "react"
import { useAuth } from "@clerk/nextjs"
import { Layers } from "lucide-react"
import Link from "next/link"
import { useRouter } from "next/navigation"

import { Navbar } from "@/components/navbar"
import { previewCollections } from "@/lib/final-collections"
import {
  listTheFinalCollections
} from "@/features/finalCollection"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"
const PAGE_SIZE = 25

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


  const lastrowRef = useRef<HTMLTableRowElement | null>(null) //used to store the last row of the current table so that we can trigger the fetch operation.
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
    getTheFinalCollections()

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
          <div className="overflow-x-auto">
            <table className="w-full min-w-[980px] border-collapse text-left text-sm">
              <thead className="text-xs font-semibold uppercase tracking-wide text-muted-foreground">
                <tr>
                  <th scope="col" className="py-2.5 pr-5 pl-0">
                    Collection
                  </th>
                  <th scope="col" className="px-4 py-2.5">
                    Category
                  </th>
                  <th scope="col" className="px-4 py-2.5 text-right">
                    Articles
                  </th>
                  <th scope="col" className="px-4 py-2.5 text-right">
                    Score
                  </th>
                  <th scope="col" className="px-4 py-2.5">
                    Quality / popularity
                  </th>
                  <th scope="col" className="py-2.5 pr-0 pl-5 text-right">
                    Created
                  </th>
                </tr>
              </thead>
              <tbody className="divide-y divide-border">
                {finalCollections.map((collection, index) => (
                  <tr
                    key={
                      collection.id
                    }
                    ref={
                      index === finalCollections.length - 1 ? lastrowRef : null
                    }   // if this particular row is the last one , it will be assigned with the ref , so that we can use them as reference
                    onClick={(event) => {
                      if (
                        event.target instanceof Element &&
                        event.target.closest("a")
                      ) {
                        return
                      }
                      router.push(`/finalCollections/${collection.cluster_id}`)
                    }}
                    className="collection-row-reveal cursor-pointer align-top transition-colors hover:bg-muted/20"
                    style={{ animationDelay: `${index * 100}ms` }}
                  >
                    <td className="max-w-[34rem] pt-3 pr-5 pb-5 pl-0">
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
                        {collection.unified_summary ||
                          "No summary available."}
                      </p>
                    </td>
                    <td className="whitespace-nowrap px-4 pt-3 pb-5">
                      <span className="inline-flex rounded-full border border-border bg-background px-2.5 py-1 text-xs font-medium">
                        {collection.category}
                      </span>
                    </td>
                    <td className="whitespace-nowrap px-4 pt-3 pb-5 text-right tabular-nums">
                      {collection.article_no}
                    </td>
                    <td className="whitespace-nowrap px-4 pt-3 pb-5 text-right">
                      <span className="font-semibold tabular-nums">
                        {formatScore(collection.final_collection_score)}
                      </span>
                    </td>
                    <td className="whitespace-nowrap px-4 pt-3 pb-5 text-xs text-muted-foreground">
                      <span className="block">
                        Quality{" "}
                        <span className="font-medium text-foreground">
                          {formatScore(collection.quality_factor)}
                        </span>
                      </span>
                      <span className="mt-1 block">
                        Popularity{" "}
                        <span className="font-medium text-foreground">
                          {formatScore(collection.popularity_factor)}
                        </span>
                      </span>
                    </td>
                    <td className="whitespace-nowrap pt-3 pr-0 pb-5 pl-5 text-right text-xs text-muted-foreground">
                      {formatDate(collection.created_at)}
                    </td>
                  </tr>
                ))}
              </tbody>
            </table>
          </div>
        </section>
      </main>
    </div>
  )
}
