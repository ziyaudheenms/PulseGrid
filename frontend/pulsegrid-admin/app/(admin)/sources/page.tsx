"use client"

import React, { useState } from "react"
import { useAuth } from "@clerk/nextjs"
import Link from "next/link"
import {
  Activity,
  ArrowUpRight,
  Check,
  Code,
  Film,
  Fingerprint,
  Gamepad2,
  Globe,
  Home,
  Layers,
  Link2,
  Plus,
  Radio,
  RefreshCw,
  Trophy,
  Upload,
  X,
} from "lucide-react"

import {
  createSource,
  listTheSources,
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

const scopeOptions: {
  id: source_scope
  label: string
  description: string
  icon: typeof Code
  activeClass: string
  iconClass: string
}[] = [
  {
    id: "Technical",
    label: "Technical",
    description: "Tech & development",
    icon: Code,
    activeClass:
      "border-sky-500/40 bg-sky-500/10 text-sky-700 dark:text-sky-300",
    iconClass: "text-sky-600 dark:text-sky-400",
  },
  {
    id: "Sports",
    label: "Sports",
    description: "Sports & athletics",
    icon: Trophy,
    activeClass:
      "border-emerald-500/40 bg-emerald-500/10 text-emerald-700 dark:text-emerald-300",
    iconClass: "text-emerald-600 dark:text-emerald-400",
  },
  {
    id: "Cinema",
    label: "Cinema",
    description: "Movies & media",
    icon: Film,
    activeClass:
      "border-fuchsia-500/40 bg-fuchsia-500/10 text-fuchsia-700 dark:text-fuchsia-300",
    iconClass: "text-fuchsia-600 dark:text-fuchsia-400",
  },
  {
    id: "Gaming",
    label: "Gaming",
    description: "Games & esports",
    icon: Gamepad2,
    activeClass:
      "border-violet-500/40 bg-violet-500/10 text-violet-700 dark:text-violet-300",
    iconClass: "text-violet-600 dark:text-violet-400",
  },
]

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
    source_scope: "Technical",
    crawl_pattern: "",
  })

  const { getToken } = useAuth()
  const { createSources } = useAppSelector((state) => state.source)
  const dispatch = useAppDispatch()
  const stagedCount = createSources.data.length
  const coverageCount = new Set(
    createSources.data.map((source) => source.source_scope)
  ).size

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
        },
      })
    )

    setNewSource({
      source_name: "",
      source_url: "",
      source_type: "",
      nationality: "",
      source_scope: "Technical",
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
                            ? option.activeClass
                            : "border-border bg-background text-muted-foreground hover:border-primary/30 hover:bg-muted/60"
                        }`}
                      >
                        <Icon
                          className={`mb-1 size-5 ${isSelected ? "" : option.iconClass}`}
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

          <section className="dashboard-reveal dashboard-reveal-delay-2 overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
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
                            className={`flex size-11 shrink-0 items-center justify-center rounded-xl border border-current/10 bg-current/10 ${
                              scopeOption?.iconClass ?? "text-muted-foreground"
                            }`}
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
