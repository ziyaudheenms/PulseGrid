"use client"

import Link from "next/link"
import { FormEvent, useEffect, useState } from "react"
import { useAuth } from "@clerk/nextjs"
import { Globe, Plus, RefreshCw, X } from "lucide-react"

import { Navbar } from "@/components/navbar"
import { Button } from "@/components/ui/button"
import {
  addScopes,
  addToScopeQueue,
  listScopes,
  removeFromScopeQueue,
} from "@/features/scopes"
import { useAppDispatch, useAppSelector } from "@/lib/redux/hook"
import { getTablerIcon } from "@/lib/tabler-icon"

const scopeIcon = (name: string) => getTablerIcon(name)

export default function ScopesPage() {
  const { getToken } = useAuth()
  const dispatch = useAppDispatch()
  const { queue, isLoading, isSaving } = useAppSelector((state) => state.scopes)
  const [name, setName] = useState("")
  const [mainColor, setMainColor] = useState("#6366f1")
  const [iconName, setIconName] = useState("Globe")

  useEffect(() => {
    const load = async () => {
      const token = await getToken()
      await dispatch(listScopes({ token: token || "" }))
    }
    void load()
  }, [dispatch, getToken])

  const addToQueue = (event: FormEvent) => {
    event.preventDefault()
    const scopeName = name.trim()
    if (!scopeName) return
    dispatch(addToScopeQueue({ name: scopeName, main_color: mainColor, icon_name: iconName.trim() || "Globe" }))
    setName("")
  }

  const deployQueue = async () => {
    if (!queue.length) return
    const token = await getToken()
    await dispatch(addScopes({
      token: token || "",
      scopes: queue,
    }))
  }

  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />
      <main className="mx-auto max-w-[1440px] px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-7">
          <ol className="flex items-center gap-2 text-xs font-medium">
            <li><Link href="/dashboard" className="text-muted-foreground hover:text-foreground">Dashboard</Link></li>
            <li aria-hidden="true" className="text-border">/</li>
            <li><Link href="/sources" className="text-muted-foreground hover:text-foreground">Sources</Link></li>
            <li aria-hidden="true" className="text-border">/</li>
            <li aria-current="page">Scopes</li>
          </ol>
        </nav>

        <section className="dashboard-reveal mb-7 flex items-end justify-between gap-5 border-b border-border pb-6">
          <div>
            <div className="mb-3 inline-flex items-center gap-2 text-xs font-semibold text-primary">
              <Globe className="size-4" />
              Source coverage
            </div>
            <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">Scopes</h1>
            <p className="mt-2 text-sm text-muted-foreground">Add and review scopes available to sources.</p>
          </div>
          <Button
            type="button"
            variant="outline"
            className="gap-2"
            disabled={isLoading}
            onClick={async () => {
              const token = await getToken()
              await dispatch(listScopes({ token: token || "" }))
            }}
          >
            <RefreshCw className={`size-4 ${isLoading ? "animate-spin" : ""}`} />
            Refresh
          </Button>
        </section>

        <div className="grid items-start gap-6 lg:grid-cols-[minmax(0,0.8fr)_minmax(320px,1.2fr)]">
          <section className="overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
            <div className="flex items-start gap-3 border-b border-border px-5 py-5 sm:px-6">
              <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-primary/10 text-primary">
                <Plus className="size-5" />
              </div>
              <div>
                <h2 className="font-heading text-lg font-semibold">Add scopes</h2>
                <p className="mt-1 text-sm text-muted-foreground">Separate multiple scopes with commas.</p>
              </div>
            </div>
            <form onSubmit={addToQueue} className="flex flex-col gap-4 p-5 sm:p-6">
              <label htmlFor="scope-name" className="text-sm font-medium">Scope name</label>
              <input
                id="scope-name"
                value={name}
                onChange={(event) => setName(event.target.value)}
                placeholder="e.g. Lifestyle"
                className="rounded-md border border-border bg-background px-3 py-2 text-sm outline-none focus:ring-2 focus:ring-ring"
              />
              <div className="grid grid-cols-2 gap-3">
                <div>
                  <label htmlFor="scope-color" className="mb-2 block text-sm font-medium">Main color</label>
                  <input id="scope-color" type="color" value={mainColor} onChange={(event) => setMainColor(event.target.value)} className="h-10 w-full rounded-md border border-border bg-background p-1" />
                </div>
                <div>
                  <label htmlFor="scope-icon" className="mb-2 block text-sm font-medium">Icon name</label>
                  <input id="scope-icon" value={iconName} onChange={(event) => setIconName(event.target.value)} placeholder="Globe" className="h-10 w-full rounded-md border border-border bg-background px-3 text-sm outline-none focus:ring-2 focus:ring-ring" />
                </div>
              </div>
              <Button type="submit" className="h-10 gap-2" disabled={isSaving}>
                <Plus className="size-4" />
                Add to queue
              </Button>
            </form>
          </section>

          <section className="overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
            <div className="border-b border-border px-5 py-5 sm:px-6">
              <h2 className="font-heading text-lg font-semibold">Scope queue</h2>
              <p className="mt-1 text-sm text-muted-foreground">{queue.length} scopes staged</p>
            </div>
            <div className="grid gap-3 p-5 sm:p-6">
              {queue.map((scope, index) => {
                const Icon = scopeIcon(scope.icon_name)
                return (
                <div key={`${scope.name}-${index}`} className="flex items-center gap-3 rounded-xl border border-border bg-background p-4">
                  <div className="flex size-9 items-center justify-center rounded-lg" style={{ backgroundColor: `${scope.main_color}20`, color: scope.main_color }}>
                    <Icon className="size-4" />
                  </div>
                  <div className="min-w-0 flex-1">
                    <span className="block font-heading text-sm font-semibold">{scope.name}</span>
                    <span className="block truncate text-[11px] text-muted-foreground">{scope.icon_name} · {scope.main_color}</span>
                  </div>
                  <Button type="button" variant="ghost" size="icon-sm" onClick={() => dispatch(removeFromScopeQueue(index))}>
                    <X className="size-4" />
                  </Button>
                </div>
                )
              })}
              {queue.length === 0 && (
                <p className="py-10 text-center text-sm text-muted-foreground">No scopes staged.</p>
              )}
            </div>
            {queue.length > 0 && (
              <div className="border-t border-border p-5 sm:p-6">
                <Button type="button" className="h-10 w-full gap-2" disabled={isSaving} onClick={deployQueue}>
                  <Plus className="size-4" />
                  {isSaving ? "Adding..." : `Add ${queue.length} scopes`}
                </Button>
              </div>
            )}
          </section>
        </div>
      </main>
    </div>
  )
}
