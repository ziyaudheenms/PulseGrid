"use client"

import React, { useEffect, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import Link from "next/link"
import {
  Activity,
  ArrowUpRight,
  Check,
  Fingerprint,
  Globe,
  Home,
  Layers,
  Link2,
  Plus,
  Radio,
  RefreshCw,
  Upload,
  X,
} from "lucide-react"

import {
  createSource,
  removeTheCreateStoreSource,
  updateCreateStore,
} from "@/features/sourceSlice"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"
import { source_scope } from "@/types/source"
import { Navbar } from "@/components/navbar"
import { Badge } from "@/components/ui/badge"
import { Button } from "@/components/ui/button"
import { Field, FieldLabel } from "@/components/ui/field"
import {
  InputGroup,
  InputGroupAddon,
  InputGroupInput,
} from "@/components/ui/input-group"
import { Spinner } from "@/components/ui/spinner"
import { listScopes, Scope } from "@/features/scopes"
import { getTablerIcon } from "@/lib/tabler-icon"

function scopeIcon(iconName: string) {
  return getTablerIcon(iconName)
}

const scopeOptionsFor = (scopes: Scope[]) =>
  scopes.map((scope) => ({
    id: scope.name,
    label: scope.name,
    description: `${scope.name} coverage`,
    color: scope.main_color,
    icon: scopeIcon(scope.icon_name),
  }))

function Page() {
  const [newSource, setNewSource] = useState<{
    source_name: string
    source_url: string
    source_type: string
    nationality: string
    source_scope: source_scope
    crawl_pattern: string
  }>({
    source_name: "",
    source_url: "",
    source_type: "",
    nationality: "",
    source_scope: "",
    crawl_pattern: "",
  })

  const { getToken } = useAuth()
  const dispatch = useAppDispatch()
  const scopes = useAppSelector((state) => state.scopes.items)
  const scopeOptions = scopeOptionsFor(scopes)
  useEffect(() => {
    const load = async () => {
      const token = await getToken()
      await dispatch(listScopes({ token: token || "" }))
    }
    load().catch(() => undefined)
  }, [dispatch, getToken])

  const { createSources } = useAppSelector((state) => state.source)
  const stagedCount = createSources.data.length
  const handleSourceAddition = (e: React.FormEvent) => {
    e.preventDefault()

    const source_name = newSource.source_name.trim()
    const source_url = newSource.source_url.trim()
    if (!source_name || !source_url) {
      return
    }

    dispatch(
      updateCreateStore({
        sourceDetails: {
          ...newSource,
          source_name,
          source_url,
          source_scope: newSource.source_scope || scopes[0]?.name || "",
        },
      })
    )

    setNewSource({
      source_name: "",
      source_url: "",
      source_type: "",
      nationality: "",
      source_scope: scopes[0]?.name || "",
      crawl_pattern: "",
    })
  }

  const uploadTheSources = async () => {
    const clerkJwtToken = await getToken()

    dispatch(
      createSource({
        token: clerkJwtToken || "",
      })
    )
    // dispatch(
    //   triggerEmbedding({
    //     token: clerkJwtToken || "",
    //   })
    // )
    // alert("Sources have been submitted for ingestion. You can check the ingestion status in the Ingestion tab.")
    // // dispatch(
    // //   listTheSources({
    // //     token: clerkJwtToken || "",
    // //   })
    // // )
  }

  const handleRemoveSource = (index: number) => {
    dispatch(removeTheCreateStoreSource({ index }))
  }

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />

      <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-7">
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
            <li aria-current="page" className="text-foreground">
              Sources
            </li>
          </ol>
        </nav>

        <div className="grid items-start gap-6 xl:grid-cols-[minmax(360px,0.9fr)_minmax(0,1.35fr)]">
          <section className="dashboard-reveal dashboard-reveal-delay-1 overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
            <div className="border-b border-border px-5 py-5 sm:px-6">
              <div className="flex items-start gap-3">
                <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
                  <Plus className="size-5" />
                </div>
                <div>
                  <h2 className="font-heading text-lg font-semibold tracking-tight">
                    Add a source
                  </h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Enter the details for a feed or publication.
                  </p>
                </div>
              </div>
            </div>

            <form
              onSubmit={handleSourceAddition}
              className="flex flex-col gap-5 p-5 sm:p-6"
            >
              <Field>
                <FieldLabel
                  htmlFor="source_name"
                  className="text-sm font-medium"
                >
                  Source name
                </FieldLabel>
                <InputGroup className="h-10 bg-background">
                  <InputGroupAddon align="inline-start">
                    <Globe className="size-4" />
                  </InputGroupAddon>
                  <InputGroupInput
                    id="source_name"
                    placeholder="e.g. TechCrunch"
                    required
                    value={newSource.source_name}
                    onChange={(e) =>
                      setNewSource({
                        ...newSource,
                        source_name: e.target.value,
                      })
                    }
                  />
                </InputGroup>
              </Field>

              <Field>
                <FieldLabel
                  htmlFor="source_url"
                  className="text-sm font-medium"
                >
                  Source URL
                </FieldLabel>
                <InputGroup className="h-10 bg-background">
                  <InputGroupAddon align="inline-start">
                    <Link2 className="size-4" />
                  </InputGroupAddon>
                  <InputGroupInput
                    id="source_url"
                    placeholder="e.g. https://techcrunch.com"
                    required
                    value={newSource.source_url}
                    onChange={(e) =>
                      setNewSource({ ...newSource, source_url: e.target.value })
                    }
                  />
                </InputGroup>
              </Field>

              <Field>
                <FieldLabel
                  htmlFor="source_pattern"
                  className="text-sm font-medium"
                >
                  Crawl pattern
                  <span className="font-normal text-muted-foreground">
                    {" "}
                    · optional
                  </span>
                </FieldLabel>
                <InputGroup className="h-10 bg-background">
                  <InputGroupAddon align="inline-start">
                    <Fingerprint className="size-4" />
                  </InputGroupAddon>
                  <InputGroupInput
                    id="source_pattern"
                    placeholder="Add a source regex pattern"
                    value={newSource.crawl_pattern}
                    onChange={(e) =>
                      setNewSource({
                        ...newSource,
                        crawl_pattern: e.target.value,
                      })
                    }
                  />
                </InputGroup>
              </Field>

              <div className="grid grid-cols-1 gap-4 sm:grid-cols-2">
                <Field>
                  <FieldLabel
                    htmlFor="source_type"
                    className="text-sm font-medium"
                  >
                    Type
                  </FieldLabel>
                  <InputGroup className="h-10 bg-background">
                    <InputGroupAddon align="inline-start">
                      <Radio className="size-4" />
                    </InputGroupAddon>
                    <select
                      id="source_type"
                      data-slot="input-group-control"
                      value={newSource.source_type}
                      onChange={(e) =>
                        setNewSource({
                          ...newSource,
                          source_type: e.target.value,
                        })
                      }
                      className="h-full min-w-0 flex-1 rounded-none border-0 bg-transparent px-2.5 text-sm text-foreground outline-none focus-visible:ring-0"
                    >
                      <option value="" disabled>
                        Select type
                      </option>
                      <option value="National">National</option>
                      <option value="International">International</option>
                    </select>
                  </InputGroup>
                </Field>

                <Field>
                  <FieldLabel
                    htmlFor="source_nationality"
                    className="text-sm font-medium"
                  >
                    Nationality
                  </FieldLabel>
                  <InputGroup className="h-10 bg-background">
                    <InputGroupAddon align="inline-start">
                      <Home className="size-4" />
                    </InputGroupAddon>
                    <InputGroupInput
                      id="source_nationality"
                      placeholder="e.g. India"
                      value={newSource.nationality}
                      onChange={(e) =>
                        setNewSource({
                          ...newSource,
                          nationality: e.target.value,
                        })
                      }
                    />
                  </InputGroup>
                </Field>
              </div>

              <fieldset className="min-w-0">
                <legend className="mb-2 text-sm font-medium">
                  Source scope
                </legend>
                <div className="no-scrollbar grid w-full min-w-0 grid-flow-col auto-cols-[10rem] gap-2 overflow-x-auto scroll-smooth pb-2">
                  {scopeOptions.map((option) => {
                    const Icon = option.icon
                    const isSelected = newSource.source_scope === option.id

                    return (
                      <button
                        key={option.id}
                        type="button"
                        aria-pressed={isSelected}
                        onClick={() =>
                          setNewSource({
                            ...newSource,
                            source_scope: option.id,
                          })
                        }
                        className={`flex min-h-[92px] w-full flex-col items-center justify-center gap-1 rounded-xl border px-2 py-3 text-center transition-colors focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:outline-none ${
                          isSelected
                            ? "border-primary/40 bg-primary/10 text-primary"
                            : "border-border bg-background text-muted-foreground hover:border-primary/30 hover:bg-muted/60"
                        }`}
                      >
                        <Icon
                          className="mb-1 size-5"
                          style={{ color: option.color }}
                        />
                        <span className="text-xs font-semibold">
                          {option.label}
                        </span>
                        <span className="hidden text-[10px] text-muted-foreground sm:block">
                          {option.description}
                        </span>
                      </button>
                    )
                  })}
                </div>
              </fieldset>

              <Button type="submit" className="mt-1 h-11 w-full gap-2">
                <Plus className="size-4" />
                Add to queue
              </Button>
            </form>
          </section>

          <div className="dashboard-reveal dashboard-reveal-delay-2 space-y-6">
          <section className="overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
            <div className="flex flex-col justify-between gap-4 border-b border-border px-5 py-5 sm:flex-row sm:items-center sm:px-6">
              <div className="flex items-start gap-3">
                <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-secondary text-secondary-foreground">
                  <Layers className="size-5" />
                </div>
                <div>
                  <h2 className="font-heading text-lg font-semibold tracking-tight">
                    Deployment queue
                  </h2>
                  <p className="mt-1 text-sm text-muted-foreground">
                    Review sources before sending them to the pipeline.
                  </p>
                </div>
              </div>
              <Badge variant="secondary" className="w-fit gap-1.5 px-2.5 py-1">
                <span className="size-1.5 rounded-full bg-primary" />
                {stagedCount} {stagedCount === 1 ? "source" : "sources"} staged
              </Badge>
            </div>

            <div className="p-5 sm:p-6">
              {stagedCount === 0 ? (
                <div className="flex min-h-[320px] flex-col items-center justify-center rounded-xl border border-dashed border-border bg-muted/20 px-6 py-10 text-center">
                  <div className="mb-4 flex size-14 items-center justify-center rounded-2xl bg-background text-muted-foreground shadow-sm">
                    <Layers className="size-6" />
                  </div>
                  <h3 className="font-heading text-base font-semibold">
                    Your queue is clear
                  </h3>
                  <p className="mt-2 max-w-sm text-sm leading-6 text-muted-foreground">
                    Add a source with the form to the left. It will appear here
                    for review before deployment.
                  </p>
                  <div className="mt-5 flex items-center gap-2 text-xs font-medium text-muted-foreground">
                    <Activity className="size-3.5 text-emerald-600 dark:text-emerald-400" />
                    Ready for new sources
                  </div>
                </div>
              ) : (
                <div className="max-h-[460px] space-y-3 overflow-y-auto pr-1">
                  {createSources.data.map((source, index) => {
                    const scopeOption = scopeOptions.find(
                      (option) => option.id === source.source_scope
                    )
                    const Icon = scopeOption?.icon ?? Globe

                    return (
                      <article
                        key={`${source.source_name}-${index}`}
                        className="group rounded-xl border border-border bg-background p-4 shadow-sm transition-colors hover:border-primary/25"
                      >
                        <div className="flex items-start gap-3.5">
                          <div
                            className="flex size-11 shrink-0 items-center justify-center rounded-xl border border-current/10 bg-current/10 text-muted-foreground"
                          >
                            <Icon className="size-5" />
                          </div>
                          <div className="min-w-0 flex-1">
                            <div className="flex flex-wrap items-center gap-2">
                              <h3 className="truncate font-heading text-base font-semibold">
                                {source.source_name || "Untitled source"}
                              </h3>
                              <Badge variant="outline" className="text-[10px]">
                                {source.source_scope}
                              </Badge>
                            </div>
                            {source.source_url ? (
                              <a
                                href={source.source_url}
                                target="_blank"
                                rel="noreferrer"
                                className="mt-1.5 inline-flex max-w-full items-center gap-1.5 truncate text-sm text-muted-foreground transition-colors hover:text-primary"
                              >
                                <span className="truncate">
                                  {source.source_url}
                                </span>
                                <ArrowUpRight className="size-3.5 shrink-0" />
                              </a>
                            ) : (
                              <p className="mt-1.5 text-sm text-muted-foreground">
                                No URL provided
                              </p>
                            )}
                            <dl className="mt-4 grid grid-cols-2 gap-x-5 gap-y-3 border-t border-border/70 pt-3 text-xs sm:grid-cols-3">
                              {source.source_type && (
                                <div className="min-w-0">
                                  <dt className="text-[10px] font-medium text-muted-foreground">
                                    Type
                                  </dt>
                                  <dd className="mt-0.5 truncate font-medium text-foreground">
                                    {source.source_type}
                                  </dd>
                                </div>
                              )}
                              {source.nationality && (
                                <div className="min-w-0">
                                  <dt className="text-[10px] font-medium text-muted-foreground">
                                    Nationality
                                  </dt>
                                  <dd className="mt-0.5 truncate font-medium text-foreground">
                                    {source.nationality}
                                  </dd>
                                </div>
                              )}
                              {source.crawl_pattern && (
                                <div className="min-w-0">
                                  <dt className="text-[10px] font-medium text-muted-foreground">
                                    Crawl pattern
                                  </dt>
                                  <dd className="mt-0.5 truncate font-mono text-[11px] text-foreground">
                                    {source.crawl_pattern}
                                  </dd>
                                </div>
                              )}
                            </dl>
                          </div>
                          <Button
                            type="button"
                            variant="ghost"
                            size="icon-sm"
                            aria-label={`Remove ${source.source_name || "source"} from queue`}
                            title="Remove source"
                            onClick={() => handleRemoveSource(index)}
                            className="shrink-0 text-muted-foreground hover:bg-destructive/10 hover:text-destructive"
                          >
                            <X className="size-4" />
                          </Button>
                        </div>
                      </article>
                    )
                  })}
                </div>
              )}

              {stagedCount > 0 && (
                <div className="mt-5 flex flex-col gap-4 border-t border-border pt-5 sm:flex-row sm:items-center sm:justify-between">
                  <div className="flex items-start gap-2.5 text-xs leading-5 text-muted-foreground">
                    <Check className="mt-0.5 size-4 shrink-0 text-emerald-600 dark:text-emerald-400" />
                    <span>
                      Queue reviewed. Sources will be submitted together as one
                      batch.
                    </span>
                  </div>
                  <Button
                    type="button"
                    onClick={uploadTheSources}
                    disabled={createSources.isLoading}
                    className="h-11 w-full gap-2 bg-emerald-600 text-white hover:bg-emerald-700 sm:w-auto"
                  >
                    {createSources.isLoading ? (
                      <>
                        <Spinner className="text-white" />
                        Uploading…
                      </>
                    ) : (
                      <>
                        <Upload className="size-4" />
                        Deploy {stagedCount}{" "}
                        {stagedCount === 1 ? "source" : "sources"}
                      </>
                    )}
                  </Button>
                </div>
              )}
            </div>
          </section>
          <Link
            href="/sources/scopes"
            className="group relative block w-full min-h-[230px] overflow-hidden rounded-2xl border border-border bg-card p-5 shadow-sm transition-[transform,border-color,box-shadow] duration-300 hover:-translate-y-1 hover:border-primary/35 hover:shadow-xl hover:shadow-primary/5 sm:p-6"
          >
            <ArrowUpRight className="absolute top-5 right-5 size-4 text-muted-foreground transition-transform duration-300 group-hover:-translate-y-0.5 group-hover:translate-x-0.5 group-hover:text-foreground sm:top-6 sm:right-6" />

            <div className="grid h-full grid-cols-1 items-center gap-5 sm:grid-cols-[minmax(0,1fr)_220px]">
              <div className="min-w-0 pr-2">
                <div className="flex size-11 items-center justify-center rounded-xl bg-violet-500/10 text-violet-700 transition-transform duration-300 group-hover:-rotate-3 group-hover:scale-105 dark:text-violet-300">
                  <Globe className="size-5" />
                </div>
                <h2 className="mt-5 font-heading text-lg font-semibold tracking-tight">Manage scopes</h2>
                <p className="mt-1 text-sm leading-5 text-muted-foreground">
                  Add and review the scopes available to sources.
                </p>
                <span className="mt-3 inline-flex items-center gap-1.5 text-sm font-semibold text-primary">
                  Manage coverage
                  <ArrowUpRight className="size-4 transition-transform duration-300 group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
                </span>
              </div>

              <div
                aria-hidden="true"
                className="hidden w-full rounded-2xl border border-violet-200/70 bg-white/90 p-3 shadow-[0_18px_45px_-24px_rgba(76,29,149,0.45)] transition-transform duration-500 group-hover:-translate-y-2 group-hover:rotate-[-1deg] sm:block dark:border-violet-400/20 dark:bg-card"
              >
                <div className="mb-2 flex items-center justify-between border-b border-border pb-2">
                  <div className="flex items-center gap-1.5">
                    <span className="size-1.5 rounded-full bg-violet-400" />
                    <span className="size-1.5 rounded-full bg-sky-400" />
                    <span className="size-1.5 rounded-full bg-emerald-400" />
                  </div>
                  <span className="rounded-full bg-violet-500 px-2 py-0.5 text-[10px] font-bold text-white">
                    {scopes.length}
                  </span>
                </div>
                {[["bg-violet-400", "bg-violet-100"], ["bg-sky-400", "bg-sky-100"], ["bg-emerald-400", "bg-emerald-100"]].map(
                  ([dot, line], index) => (
                    <div
                      key={index}
                      className="mt-1.5 flex items-center gap-2 rounded-lg border border-border/70 bg-background px-2 py-1.5"
                    >
                      <span className={`size-2 shrink-0 rounded-full ${dot}`} />
                      <span className={`h-1.5 flex-1 rounded-full ${line}`} />
                    </div>
                  ),
                )}
              </div>
            </div>
          </Link>
          </div>
        </div>

        <div className="mt-6 flex items-center justify-center gap-2 text-xs text-muted-foreground">
          <RefreshCw className="size-3.5" />
          Sources are validated by the ingestion pipeline after deployment
        </div>
      </main>
    </div>
  )
}

export default Page
