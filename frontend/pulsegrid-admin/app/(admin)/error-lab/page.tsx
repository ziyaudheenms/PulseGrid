"use client"

import Link from "next/link"
import { ArrowLeft, Bug, CircleAlert, RefreshCw } from "lucide-react"

import { Navbar } from "@/components/navbar"
import { Button } from "@/components/ui/button"

export default function ErrorLabPage() {
  return (
    <div className="min-h-screen bg-muted/30 text-foreground">
      <Navbar />

      <main className="mx-auto max-w-360 px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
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
              Error lab
            </li>
          </ol>
        </nav>

        <section className="dashboard-reveal overflow-hidden rounded-2xl border border-border bg-card shadow-sm">
          <div className="flex flex-col gap-5 border-b border-border px-5 py-5 sm:flex-row sm:items-center sm:justify-between sm:px-6">
            <div className="flex items-start gap-3">
              <div className="flex size-10 shrink-0 items-center justify-center rounded-xl bg-rose-500/10 text-rose-700">
                <Bug className="size-5" />
              </div>
              <div>
                <h1 className="font-heading text-xl font-semibold tracking-tight">
                  Error lab
                </h1>
                <p className="mt-1 text-sm text-muted-foreground">
                  Review pipeline failures and trace issues to their source.
                </p>
              </div>
            </div>
            <div className="flex items-center gap-2">
              <Button
                variant="outline"
                className="h-9 gap-2"
                onClick={() => window.location.reload()}
              >
                <RefreshCw className="size-4" />
                Refresh
              </Button>
              <Link
                href="/dashboard"
                className="inline-flex h-9 items-center gap-2 rounded-md border border-border px-3 text-sm font-medium transition-colors hover:bg-muted"
              >
                <ArrowLeft className="size-4" />
                Dashboard
              </Link>
            </div>
          </div>

          <div className="grid min-h-72 place-items-center px-5 py-12 text-center sm:px-6">
            <div className="max-w-sm">
              <div className="mx-auto flex size-12 items-center justify-center rounded-full bg-muted text-muted-foreground">
                <CircleAlert className="size-5" />
              </div>
              <h2 className="mt-4 font-heading text-base font-semibold">
                No pipeline errors
              </h2>
              <p className="mt-1 text-sm leading-6 text-muted-foreground">
                Captured pipeline failures will appear here with their stage,
                source, and error details.
              </p>
            </div>
          </div>
        </section>
      </main>
    </div>
  )
}
