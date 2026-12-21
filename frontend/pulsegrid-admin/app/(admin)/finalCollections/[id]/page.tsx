"use client"

import Link from "next/link"
import { use, useEffect, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import { AnimatePresence, motion } from "motion/react"
import { ChevronDown, Copy, Check } from "lucide-react"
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
import { DetailedFinalCollection } from "@/features/finalCollection"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"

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

function topSummary(summary?: string) {
  if (!summary) return "No summary available."
  const sentences = summary.match(/[^.!?]+[.!?]+|[^.!?]+$/g)?.map((sentence) => sentence.trim()).filter(Boolean) || []
  return sentences[0] || summary
}

export default function FinalCollectionDetailPage({
  params,
}: {
  params: Promise<{ id: string }>
}) {
  const { id } = use(params)
  const { getToken } = useAuth()
  const dispatch = useAppDispatch()
  const { data: collection, loading } = useAppSelector((state) => state.finalCollection.detailedCollectionReport)
  const [expandedArticle, setExpandedArticle] = useState<number | null>(null)
  const [copiedPrompt, setCopiedPrompt] = useState(false)

  const copyChatPrompt = async () => {
    if (!collection?.chatPrompt) return
    await navigator.clipboard.writeText(collection.chatPrompt)
    setCopiedPrompt(true)
    window.setTimeout(() => setCopiedPrompt(false), 1600)
  }

  useEffect(() => {
    const load = async () => {
      const token = await getToken()
      await dispatch(DetailedFinalCollection({ token: token || "", current_collection_id: id }))
    }
    void load()
  }, [dispatch, getToken, id])

  if (loading) {
    return (
      <div className="min-h-screen bg-muted/30 text-foreground">
        <Navbar />
        <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12">
          <p className="text-sm text-muted-foreground">Loading collection...</p>
        </main>
      </div>
    )
  }

  if (!collection) {
    return (
      <div className="min-h-screen bg-muted/30 text-foreground">
        <Navbar />
        <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12">
          <p className="text-sm text-muted-foreground">Collection report not available.</p>
        </main>
      </div>
    )
  }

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
                  <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">
                    {collection.collection_title || collection.articles?.[0]?.title || `Collection ${collection.cluster_id ?? ""}`}
                  </h1>
                  <p className="mt-3 max-w-3xl text-sm leading-6 text-muted-foreground">{topSummary(collection.unified_summary)}</p>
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
                    <div className="overflow-hidden border border-border bg-card">
                      <div className="flex h-11 items-center justify-between border-b border-border bg-muted/30 px-3">
                        <div className="flex items-center gap-2">
                          <span className="size-2 rounded-full bg-rose-400" />
                          <span className="size-2 rounded-full bg-amber-400" />
                          <span className="size-2 rounded-full bg-emerald-400" />
                          <span className="ml-2 font-mono text-xs text-muted-foreground">collection-chat-prompt.md</span>
                        </div>
                        <button
                          type="button"
                          onClick={copyChatPrompt}
                          className="inline-flex h-7 items-center gap-1.5 rounded-md border border-border bg-background px-2 text-xs font-medium text-muted-foreground transition-colors hover:text-foreground"
                        >
                          {copiedPrompt ? <Check className="size-3.5 text-emerald-600" /> : <Copy className="size-3.5" />}
                          {copiedPrompt ? "Copied" : "Copy"}
                        </button>
                      </div>
                      <div className="p-5">
                        <div className="mb-4 flex items-center gap-2 border-b border-border pb-3">
                          <span className="rounded-full bg-primary/10 px-2 py-1 font-mono text-[10px] font-semibold text-primary">MARKDOWN</span>
                          <span className="text-xs text-muted-foreground">{collection.chatPrompt.length} characters</span>
                        </div>
                        <pre className="h-72 overflow-y-auto whitespace-pre-wrap overscroll-contain pr-2 font-mono text-[13px] leading-7 text-foreground [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
                          {collection.chatPrompt}
                        </pre>
                      </div>
                    </div>
                  </section>
                )}

                <section
                  className={`dashboard-reveal ${collection.shared_facts?.length ? "border-b border-border" : ""}`}
                  style={{ animationDelay: "490ms" }}
                >
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Shared facts</h2>
                  </div>
                  <div className="max-h-80 divide-y divide-border overflow-y-auto overscroll-contain [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
                    {(collection.shared_facts || []).length ? collection.shared_facts?.map((fact, index) => (
                      <div key={`${fact}-${index}`} className="dashboard-reveal flex gap-3 py-4 text-sm leading-6" style={{ animationDelay: `${530 + index * 60}ms` }}>
                        <span className="mt-0.5 flex size-6 shrink-0 items-center justify-center rounded-full bg-primary/10 text-xs font-semibold text-primary">{index + 1}</span>
                        <span>{fact}</span>
                      </div>
                    )) : <p className="text-sm text-muted-foreground">No shared facts recorded.</p>}
                  </div>
                </section>

                <section
                  className={`dashboard-reveal ${collection.dissimilarities?.length ? "border-b border-border" : ""}`}
                  style={{ animationDelay: "690ms" }}
                >
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Dissimilarities</h2>
                  </div>
                  <div className="max-h-80 divide-y divide-border overflow-y-auto overscroll-contain [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
                    {(collection.dissimilarities || []).length ? collection.dissimilarities?.map((item, index) => {
                      const dissimilarity = typeof item === "string"
                        ? { difference_topic: `Dissimilarity ${index + 1}`, how_sources_report_it: item }
                        : item
                      return (
                        <div key={`${dissimilarity.difference_topic}-${index}`} className="dashboard-reveal py-4" style={{ animationDelay: `${730 + index * 60}ms` }}>
                          <h3 className="font-heading text-sm font-semibold">{dissimilarity.difference_topic || "Dissimilarity"}</h3>
                          <p className="mt-1 text-sm leading-6 text-muted-foreground">{dissimilarity.how_sources_report_it || "No description."}</p>
                        </div>
                      )
                    }) : <p className="text-sm text-muted-foreground">No dissimilarities recorded.</p>}
                  </div>
                </section>

                <section className="dashboard-reveal border-b border-border" style={{ animationDelay: "850ms" }}>
                  <div className="py-5">
                    <h2 className="font-heading text-lg font-semibold">Contributing articles</h2>
                  </div>
                  <div className="divide-y divide-border">
                    {(collection.articles || []).map((article, index) => {
                      const isExpanded = expandedArticle === index
                      return (
                        <article key={article.id || `${article.title}-${index}`} className="dashboard-reveal" style={{ animationDelay: `${890 + index * 60}ms` }}>
                          <button
                            type="button"
                            aria-expanded={isExpanded}
                            onClick={() => setExpandedArticle(isExpanded ? null : index)}
                            className="group flex w-full items-start gap-3 py-4 text-left"
                          >
                            <span className="flex size-9 shrink-0 items-center justify-center rounded-md border border-border bg-background text-muted-foreground transition-colors group-hover:text-primary">
                              <FileText className="size-4" />
                            </span>
                            <div className="min-w-0 flex-1">
                              <h3 className="font-heading text-sm font-semibold leading-5">{article.title || "Untitled article"}</h3>
                              {article.url && <p className="mt-1 truncate font-mono text-[11px] text-muted-foreground">{article.url}</p>}
                            </div>
                            <ChevronDown className={`mt-0.5 size-4 shrink-0 text-muted-foreground transition-transform ${isExpanded ? "rotate-180" : ""}`} />
                          </button>
                          <AnimatePresence initial={false}>
                            {isExpanded && (
                              <motion.div
                                key="article-details"
                                initial={{ height: 0, opacity: 0, y: -10, marginBottom: 0 }}
                                animate={{ height: "auto", opacity: 1, y: 0, marginBottom: 20 }}
                                exit={{ height: 0, opacity: 0, y: -10, marginBottom: 0 }}
                                transition={{
                                  height: { duration: 0.34, ease: [0.16, 1, 0.3, 1] },
                                  opacity: { duration: 0.22 },
                                  y: { duration: 0.34, ease: [0.16, 1, 0.3, 1] },
                                  marginBottom: { duration: 0.34, ease: [0.16, 1, 0.3, 1] },
                                }}
                                style={{ transformOrigin: "top" }}
                                className="overflow-hidden border-y border-border bg-muted/20"
                              >
                                <div className="max-h-[540px] overflow-y-auto overscroll-contain [scrollbar-width:none] [&::-webkit-scrollbar]:hidden">
                                  <div className="grid border-b border-border sm:grid-cols-2">
                                    {[
                                      ["Category", article.category || "—"],
                                      ["Genuinity", typeof article.genunity_score === "number" ? article.genunity_score.toFixed(2) : "—"],
                                      ["MATTR", typeof article.mattr === "number" ? article.mattr.toFixed(2) : "—"],
                                      ["Depth score", typeof article.ranking_depth_score === "number" ? article.ranking_depth_score.toFixed(2) : "—"],
                                      ["Unique concepts", String(article.unique_concepts)],
                                      ["Total concepts", String(article.total_concepts)],
                                      ["Quantity count", String(article.quantity_count)],
                                      ["Entity count", String(article.entity_count)],
                                    ].map(([label, value]) => (
                                      <div key={label} className="border-border px-4 py-3 odd:border-r">
                                        <dt className="text-[11px] font-medium uppercase tracking-wide text-muted-foreground">{label}</dt>
                                        <dd className="mt-1 text-sm font-semibold">{value}</dd>
                                      </div>
                                    ))}
                                  </div>
                                  <div className="px-4 py-4">
                                    {article.body && <p className="text-sm leading-7 text-muted-foreground">{article.body}</p>}
                                    {article.url && (
                                      <a href={article.url} target="_blank" rel="noreferrer" className="mt-4 inline-flex items-center gap-1 text-sm font-medium text-primary">
                                        Open article <ArrowUpRight className="size-3.5" />
                                      </a>
                                    )}
                                  </div>
                                </div>
                              </motion.div>
                            )}
                          </AnimatePresence>
                        </article>
                      )
                    })}
                    {!(collection.articles || []).length && <p className="py-4 text-sm text-muted-foreground">No articles recorded.</p>}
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
