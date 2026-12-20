import { notFound } from "next/navigation"
import { ArrowUpRight, Layers } from "lucide-react"
import Link from "next/link"

import { Navbar } from "@/components/navbar"
import { previewCollections } from "@/lib/final-collections"
import { DetailRouteMarker } from "./detail-route-marker"

type CollectionDetailPageProps = {
  params: Promise<{ clusterId: string }>
}

function formatScore(value: number) {
  return value.toFixed(2)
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

export default async function CollectionDetailPage({
  params,
}: CollectionDetailPageProps) {
  const { clusterId } = await params
  const collection = previewCollections.find(
    (item) => item.cluster_id === Number(clusterId)
  )

  if (!collection) notFound()

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <DetailRouteMarker />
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
            <li aria-hidden="true" className="text-border">/</li>
            <li>
              <Link
                href="/finalCollections"
                className="text-muted-foreground transition-colors hover:text-foreground"
              >
                Final collections
              </Link>
            </li>
            <li aria-hidden="true" className="text-border">/</li>
            <li aria-current="page">Cluster {collection.cluster_id}</li>
          </ol>
        </nav>

        <header className="dashboard-reveal mb-7 flex flex-col justify-between gap-5 border-b border-border pb-6 sm:flex-row sm:items-end">
          <div>
            <div className="mb-3 inline-flex items-center gap-2 text-xs font-semibold text-primary">
              <span className="size-2 rounded-full bg-primary" />
              Completed story
            </div>
            <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">
              Cluster {collection.cluster_id}
            </h1>
            <p className="mt-2 max-w-2xl text-sm leading-6 text-muted-foreground">
              {collection.category} collection with {collection.article_no} contributing {collection.article_no === 1 ? "article" : "articles"}.
            </p>
          </div>
          <span className="inline-flex h-9 w-fit items-center gap-2 rounded-md border border-border bg-card px-3 text-sm font-medium">
            <Layers className="size-4 text-primary" />
            {collection.category}
          </span>
        </header>

        <div className="grid gap-8 lg:grid-cols-[minmax(0,1.5fr)_minmax(16rem,0.8fr)]">
          <div className="space-y-8">
            <section className="dashboard-reveal dashboard-reveal-delay-1">
              <h2 className="mb-3 font-heading text-lg font-semibold">
                Unified summary
              </h2>
              <p className="max-w-3xl text-sm leading-7 text-muted-foreground">
                {collection.unified_summary || "No summary available."}
              </p>
            </section>

            {collection.shared_facts.length > 0 && (
              <section className="dashboard-reveal dashboard-reveal-delay-2 border-t border-border pt-6">
                <h2 className="mb-3 font-heading text-lg font-semibold">
                  Shared facts
                </h2>
                <ul className="space-y-3">
                  {collection.shared_facts.map((fact, index) => (
                    <li
                      key={`${fact}-${index}`}
                      className="collection-detail-item flex gap-3 text-sm leading-6 text-muted-foreground"
                      style={{ animationDelay: `${index * 80}ms` }}
                    >
                      <span className="mt-2 size-1.5 shrink-0 rounded-full bg-primary" />
                      {fact}
                    </li>
                  ))}
                </ul>
              </section>
            )}

            <section className="dashboard-reveal dashboard-reveal-delay-3 border-t border-border pt-6">
              <h2 className="mb-4 font-heading text-lg font-semibold">
                Contributing articles
              </h2>
              <ol className="divide-y divide-border border-y border-border">
                {collection.article_details.map((article, index) => (
                  <li
                    key={article._id ?? `${article.url}-${index}`}
                    className="collection-detail-item flex items-center justify-between gap-4 py-4"
                    style={{ animationDelay: `${index * 80}ms` }}
                  >
                    <span className="flex min-w-0 items-center gap-3 text-sm">
                      <span className="grid size-7 shrink-0 place-items-center rounded-full bg-muted text-xs font-semibold text-muted-foreground">
                        {index + 1}
                      </span>
                      <span className="truncate">{article.title}</span>
                    </span>
                    {article.url && (
                      <a
                        href={article.url}
                        target="_blank"
                        rel="noreferrer"
                        aria-label={`Open article: ${article.title}`}
                        className="shrink-0 text-muted-foreground transition-colors hover:text-primary"
                      >
                        <ArrowUpRight className="size-4" />
                      </a>
                    )}
                  </li>
                ))}
              </ol>
            </section>
          </div>

          <aside className="dashboard-reveal dashboard-reveal-delay-2 h-fit border-t border-border pt-5 lg:border-l lg:border-t-0 lg:pl-6 lg:pt-0">
            <h2 className="mb-4 font-heading text-base font-semibold">
              Collection metrics
            </h2>
            <dl className="divide-y divide-border border-y border-border">
              <div className="collection-detail-item flex items-center justify-between gap-4 py-3 text-sm" style={{ animationDelay: "0ms" }}>
                <dt className="text-muted-foreground">Collection score</dt>
                <dd className="font-semibold tabular-nums">{formatScore(collection.final_collection_score)}</dd>
              </div>
              <div className="collection-detail-item flex items-center justify-between gap-4 py-3 text-sm" style={{ animationDelay: "80ms" }}>
                <dt className="text-muted-foreground">Quality</dt>
                <dd className="font-medium tabular-nums">{formatScore(collection.quality_factor)}</dd>
              </div>
              <div className="collection-detail-item flex items-center justify-between gap-4 py-3 text-sm" style={{ animationDelay: "160ms" }}>
                <dt className="text-muted-foreground">Popularity</dt>
                <dd className="font-medium tabular-nums">{formatScore(collection.popularity_factor)}</dd>
              </div>
              <div className="collection-detail-item flex items-center justify-between gap-4 py-3 text-sm" style={{ animationDelay: "240ms" }}>
                <dt className="text-muted-foreground">Created</dt>
                <dd className="text-right text-muted-foreground">{formatDate(collection.created_at)}</dd>
              </div>
            </dl>
          </aside>
        </div>
      </main>
    </div>
  )
}