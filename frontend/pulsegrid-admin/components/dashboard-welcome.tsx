"use client"

import { useEffect, useState } from "react"
import { useUser } from "@clerk/nextjs"
import { Activity, ArrowUpRight, Globe, Layers } from "lucide-react"
import {
  triggerDataPipeline
} from "@/features/sourceSlice"
import { useAppDispatch } from "@/lib/redux/hook"
import { useAuth } from "@clerk/nextjs"
import { Button } from "./ui/button"
import { listScopes } from "@/features/scopes"
import { useAppSelector } from "@/lib/redux/hook"


export function DashboardWelcome() {
  const { user } = useUser()
  const dispatch = useAppDispatch()
  const { getToken } = useAuth()
  const [deploymentStatus, setDeploymentStatus] = useState("Loading...")
  const scopes = useAppSelector((state) => state.scopes.items)
  const sourcesWeHave = 9
  const displayName = user?.firstName || user?.fullName || user?.username || "Admin"
  
  const TriggerTheEngine = async () => {
      const clerkJwtToken = await getToken()
  
      dispatch(
        triggerDataPipeline({
          token: clerkJwtToken || "",
        })
      )
  }
  
  
  useEffect(() => {
    async function loadDeploymentStatus() {
      try {
        const response = await fetch("/api/deployment-status")
        if (!response.ok) {
          throw new Error("Failed to load deployment status")
        }

        const data: { deploymentStatus: string | null } = await response.json()
        setDeploymentStatus(data.deploymentStatus ?? "Unknown")
      } catch (error) {
        console.error("Could not retrieve deployment status", error)
        setDeploymentStatus("Unavailable")
      }
    }

    void loadDeploymentStatus()
  }, [])

  useEffect(() => {
    const loadScopes = async () => {
      const token = await getToken()
      await dispatch(listScopes({ token: token || "" }))
    }
    void loadScopes()
  }, [dispatch, getToken])

  return (
    <section className="-mx-4 overflow-hidden border-b border-border bg-card/70 sm:-mx-6 lg:-mx-8">
      <div className="dashboard-reveal flex flex-col justify-between gap-6 px-5 py-4 sm:px-8 sm:py-5 lg:flex-row lg:items-end">
        <div>
          <div className="mb-4 inline-flex items-center gap-2 text-xs font-semibold text-primary">
            <span className="size-2 rounded-full bg-primary" />
            PulseGrid control room
          </div>
          <h1 className="font-heading text-3xl font-semibold tracking-tight sm:text-4xl">
            Welcome back, {displayName}
          </h1>
          <p className="mt-2 max-w-xl text-sm leading-6 text-muted-foreground">
            Your workspace is ready. Review your staged sources and keep your
            coverage moving.
          </p>
        </div>

        <Button
          className="group inline-flex h-10 shrink-0 items-center justify-center gap-2 rounded-md bg-primary px-4 text-sm font-medium text-primary-foreground transition-colors hover:bg-primary/90"
          onClick={() => {
            TriggerTheEngine()
          }}
        >
          Manage sources
          <ArrowUpRight className="size-4 transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
        </Button>
      </div>

      <div className="grid border-t border-border sm:grid-cols-3">
        <article className="dashboard-reveal dashboard-reveal-delay-1 border-b border-border px-5 py-5 sm:border-r sm:border-b-0 sm:px-8">
          <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
            <Layers className="size-4" />
            Sources we have
          </div>
          <p className="mt-2 font-heading text-2xl font-semibold">
            {sourcesWeHave}
          </p>
          <p className="mt-1 text-xs text-muted-foreground">
            Configured source feeds
          </p>
        </article>

        <article className="dashboard-reveal dashboard-reveal-delay-2 border-b border-border px-5 py-5 sm:border-r sm:border-b-0 sm:px-8">
          <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
            <Globe className="size-4" />
            Scopes we expand
          </div>
          <p className="mt-2 font-heading text-2xl font-semibold">
            {scopes.length}
          </p>
          <p className="mt-1 text-xs text-muted-foreground">
            {scopes.map((scope) => scope.name).join(", ") || "No scopes configured"}
          </p>
        </article>

        <article className="dashboard-reveal dashboard-reveal-delay-3 px-5 py-5 sm:px-8">
          <div className="flex items-center gap-2 text-xs font-medium text-muted-foreground">
            <Activity className="size-4" />
            Deployment queue
          </div>
          <p className="mt-2 font-heading text-2xl font-semibold">
            {deploymentStatus}
          </p>
        </article>
      </div>
    </section>
  )
}