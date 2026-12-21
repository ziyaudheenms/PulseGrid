"use client"

import Link from "next/link"
import { use } from "react"
import {
  ArrowLeft,
  ArrowUpRight,
  CalendarDays,
  ChartNoAxesCombined,
  FileText,
  Hash,
  Sparkles,
  ThumbsUp,
} from "lucide-react"

import { Navbar } from "@/components/navbar"

type Article = {
  _id?: string
  title?: string
  body?: string
  url?: string
  category?: string
}

type Collection = {
  _id?: string
  cluster_id?: number
  category?: string
  article_no?: number
  created_at?: string
  updated_at?: string
  best_article_id?: string
  final_collection_score?: number
  popularity_factor?: number
  quality_factor?: number
  unified_summary?: string
  article_ids?: string[]
  dissimilarities?: { title?: string; description?: string }[]
  shared_facts?: string[]
  article_details?: Article[]
  chatPrompt?: string
}

function formatDate(value?: string) {
  if (!value) return "—"
  const date = new Date(value)
  return Number.isNaN(date.getTime())
    ? "—"
    : date.toLocaleDateString(undefined, { year: "numeric", month: "long", day: "numeric" })
}

function formatScore(value?: number) {
  return typeof value === "number" && Number.isFinite(value) ? value.toFixed(2) : "—"
}

const mockCollection: Collection = {
  _id: "6b25a9445808e4e5",
  cluster_id: 104,
  category: "Technology",
  article_no: 4,
  created_at: "2026-12-18T09:30:00Z",
  updated_at: "2026-12-18T12:45:00Z",
  best_article_id: "article-1",
  final_collection_score: 0.92,
  popularity_factor: 88,
  quality_factor: 0.95,
  unified_summary:
    "Coverage focused on a major shift in AI-assisted software development, including new platform tools, developer reactions, and questions about accuracy and oversight.",
  article_ids: ["article-1", "article-2", "article-3", "article-4"],
  dissimilarities: [
    {
      title: "Adoption outlook",
      description: "One report emphasizes near-term productivity gains, while another is more cautious about workflow changes and reliability.",
    },
    {
      title: "Regulatory focus",
      description: "Coverage differs on whether new controls should come primarily from vendors or from public policy.",
    },
  ],
  shared_facts: [
    "Multiple reports identify AI-assisted coding tools as the primary subject.",
    "The announcements affect individual developers and enterprise engineering teams.",
    "Sources agree that human review remains important for generated code.",
  ],
  article_details: [
    {
      _id: "article-1",
      title: "New development platform expands AI coding capabilities",
      url: "https://example.com/ai-development-platform",
      category: "Technology",
      body: "The platform introduces broader code generation, review, and deployment features for engineering teams.",
    },
    {
      _id: "article-2",
      title: "Developers weigh productivity gains against review burden",
      url: "https://example.com/developer-reactions",
      category: "Technology",
      body: "Developer interviews highlight faster prototyping alongside continued concerns about correctness and maintainability.",
    },
    {
      _id: "article-3",
      title: "Enterprises explore controls for AI-generated code",
      url: "https://example.com/enterprise-controls",
      category: "Technology",
      body: "Enterprise leaders are evaluating approval workflows, auditing, and policy controls for generated changes.",
    },
  ],
  chatPrompt:
    "Using the collection below, provide a source-grounded overview of the central story. Explain the shared facts across the contributing articles, preserve meaningful distinctions in emphasis or framing, and identify any notable disagreements or uncertainty. Keep attribution clear, separate confirmed information from analysis, and avoid introducing claims that are not supported by the supplied articles. When relevant, briefly explain why the coverage may differ across outlets and note the implications for developers and engineering organizations.",
}

export default function FinalCollectionDetailPage({
  params,
}: {
  params: Promise<{ id: string }>
}) {
  const { id } = use(params)
  const collection = mockCollection

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />
      <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-7">
          <ol className="flex items-center gap-2 text-xs font-medium">
            <li><Link href="/dashboard" className="text-muted-foreground hover:text-foreground">Dashboard</Link></li>
            <li aria-hidden="true" className="text-border">/</li>
            <li><Link href="/finalCollections" className="text-muted-foreground hover:text-foreground">Final collections</Link></li>
            <li aria-hidden="true" className="text-border">/</li>
            <li aria-current="page">Collection</li>
          </ol>
        </nav>

        <>
            <section className="dashboard-reveal mb-7 border-b border-border pb-7">
              <Link href="/finalCollections" className="mb-5 inline-flex items-center gap-2 text-sm font-medium text-muted-foreground hover:text-foreground">
                <ArrowLeft className="size-4" />
                Back to collections
              </Link>
              <div className="flex flex-col gap-5 sm:flex-row sm:items-end sm:justify-between">
                <div className="max-w-4xl">
                  <div className="mb-3 flex flex-wrap items-center gap-2">
                    <span className="inline-flex rounded-full border border-border bg-card px-2.5 py-1 text-xs font-medium">{collection.category || "Uncategorized"}</span>
                    {typeof collection.cluster_id === "number" && <span className="text-xs text-muted-foreground">Cluster {collection.cluster_id}</span>}
                  </div>
                  <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">Collection {collection.cluster_id ?? ""}</h1>
                  <p className="mt-3 text-sm leading-6 text-muted-foreground">{collection.unified_summary || "No summary available."}</p>
                </div>
              </div>
            </section>

            <div className="mt-6 grid gap-6 lg:grid-cols-[minmax(0,1fr)_340px]">
              <div className="space-y-6">
                <section className="dashboard-reveal border-b border-border pb-6" style={{ animationDelay: "330ms" }}>
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Unified summary</h2>
                  </div>
                  <p className="text-sm leading-7 text-muted-foreground">{collection.unified_summary || "No summary available."}</p>
                </section>

                {collection.chatPrompt && (
                  <section className="dashboard-reveal border-b border-border pb-6" style={{ animationDelay: "410ms" }}>
                    <div className="py-5">
                      <h2 className="font-heading text-lg font-semibold">Chat prompt</h2>
                    </div>
                    <p className="text-sm leading-7 whitespace-pre-wrap text-muted-foreground">
                      {collection.chatPrompt}
                    </p>
                  </section>
                )}

                <section className="dashboard-reveal border-b border-border" style={{ animationDelay: "490ms" }}>
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Shared facts</h2>
                  </div>
                  <div className="divide-y divide-border">
                    {(collection.shared_facts || []).length ? collection.shared_facts?.map((fact, index) => (
                      <div key={`${fact}-${index}`} className="dashboard-reveal flex gap-3 py-4 text-sm leading-6" style={{ animationDelay: `${530 + index * 60}ms` }}>
                        <span className="mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">{index + 1}</span>
                        <span>{fact}</span>
                      </div>
                    )) : <p className="text-sm text-muted-foreground">No shared facts recorded.</p>}
                  </div>
                </section>

                <section className="dashboard-reveal border-b border-border" style={{ animationDelay: "690ms" }}>
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Dissimilarities</h2>
                  </div>
                  <div className="divide-y divide-border">
                    {(collection.dissimilarities || []).length ? collection.dissimilarities?.map((item, index) => (
                      <div key={`${item.title}-${index}`} className="dashboard-reveal py-4" style={{ animationDelay: `${730 + index * 60}ms` }}>
                        <h3 className="font-heading text-sm font-semibold">{item.title || "Dissimilarity"}</h3>
                        <p className="mt-1 text-sm leading-6 text-muted-foreground">{item.description || "No description."}</p>
                      </div>
                    )) : <p className="text-sm text-muted-foreground">No dissimilarities recorded.</p>}
                  </div>
                </section>

                <section className="dashboard-reveal border-b border-border" style={{ animationDelay: "850ms" }}>
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Contributing articles</h2>
                  </div>
                  <div className="divide-y divide-border">
                    {(collection.article_details || []).map((article, index) => (
                      <article key={article._id || `${article.title}-${index}`} className="dashboard-reveal py-4" style={{ animationDelay: `${890 + index * 60}ms` }}>
                        <div className="flex items-start gap-3">
                          <FileText className="mt-0.5 size-4 shrink-0 text-primary" />
                          <div className="min-w-0">
                            {article.url ? (
                              <a href={article.url} target="_blank" rel="noreferrer" className="font-heading text-sm font-semibold hover:text-primary">
                                {article.title || "Untitled article"}
                                <ArrowUpRight className="ml-1 inline size-3.5" />
                              </a>
                            ) : <h3 className="font-heading text-sm font-semibold">{article.title || "Untitled article"}</h3>}
                            {article.body && <p className="mt-2 line-clamp-3 text-sm leading-6 text-muted-foreground">{article.body}</p>}
                          </div>
                        </div>
                      </article>
                    ))}
                    {!(collection.article_details || []).length && <p className="py-4 text-sm text-muted-foreground">No article details recorded.</p>}
                  </div>
                </section>
              </div>

              <aside className="space-y-6">
                <section className="dashboard-reveal border-b border-border" style={{ animationDelay: "330ms" }}>
                  <h2 className="font-heading text-lg font-semibold">Collection details</h2>
                  <dl className="mt-5 divide-y divide-border text-sm">
                    <div className="dashboard-reveal grid grid-cols-[28px_1fr] items-start gap-3 py-3" style={{ animationDelay: "410ms" }}>
                      <ChartNoAxesCombined className="mt-0.5 size-4 text-muted-foreground" />
                      <div>
                        <dt className="text-xs font-medium text-muted-foreground">Final score</dt>
                        <dd className="mt-1 font-heading text-lg font-semibold">{formatScore(collection.final_collection_score)}</dd>
                      </div>
                    </div>
                    <div className="dashboard-reveal grid grid-cols-[28px_1fr] items-start gap-3 py-3" style={{ animationDelay: "470ms" }}>
                      <Sparkles className="mt-0.5 size-4 text-muted-foreground" />
                      <div>
                        <dt className="text-xs font-medium text-muted-foreground">Quality</dt>
                        <dd className="mt-1 font-heading text-lg font-semibold">{formatScore(collection.quality_factor)}</dd>
                      </div>
                    </div>
                    <div className="dashboard-reveal grid grid-cols-[28px_1fr] items-start gap-3 py-3" style={{ animationDelay: "530ms" }}>
                      <ThumbsUp className="mt-0.5 size-4 text-muted-foreground" />
                      <div>
                        <dt className="text-xs font-medium text-muted-foreground">Popularity</dt>
                        <dd className="mt-1 font-heading text-lg font-semibold">{formatScore(collection.popularity_factor)}</dd>
                      </div>
                    </div>
                    <div className="dashboard-reveal grid grid-cols-[28px_1fr] items-start gap-3 py-3" style={{ animationDelay: "590ms" }}>
                      <CalendarDays className="mt-0.5 size-4 text-muted-foreground" />
                      <div>
                        <dt className="text-xs font-medium text-muted-foreground">Created</dt>
                        <dd className="mt-1 font-medium">{formatDate(collection.created_at)}</dd>
                      </div>
                    </div>
                    <div className="dashboard-reveal grid grid-cols-[28px_1fr] items-start gap-3 py-3 last:pb-5" style={{ animationDelay: "650ms" }}>
                      <Hash className="mt-0.5 size-4 text-muted-foreground" />
                      <div className="min-w-0">
                        <dt className="text-xs font-medium text-muted-foreground">Route ID</dt>
                        <dd className="mt-1 break-all font-mono text-xs font-medium">{id}</dd>
                      </div>
                    </div>
                  </dl>
                </section>
              </aside>
            </div>
        </>
      </main>
    </div>
  )
}
