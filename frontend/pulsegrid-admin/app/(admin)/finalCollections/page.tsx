"use client"

import React, { useEffect, useState } from "react"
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
  const collections = previewCollections

  const { getToken } = useAuth()
  const { finalCollections } = useAppSelector((state) => state.finalCollection)
  const dispatch = useAppDispatch()

  const getTheFinalCollections = async () => {
    const clerkJwtToken = await getToken()

    dispatch(
      listTheFinalCollections({
        token: clerkJwtToken || "",
      })
    )
  }


  useEffect(()=> {
    getTheFinalCollections()
  },[])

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
          <div className="inline-flex h-10 w-fit shrink-0 items-center gap-2 rounded-md border border-border bg-card px-3 text-sm text-muted-foreground">
            <Layers className="size-4 text-primary" />
            Design preview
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
                    {collections.map((collection, index) => (
                      <tr
                        key={
                          collection._id ??
                          `${collection.cluster_id}-${collection.category}-${index}`
                        }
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
                              href={`/finalCollections/${collection.cluster_id}`}
                              className="font-heading font-semibold transition-colors hover:text-primary"
                              onClick={(event) => event.stopPropagation()}
                            >
                              Cluster {collection.cluster_id}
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
