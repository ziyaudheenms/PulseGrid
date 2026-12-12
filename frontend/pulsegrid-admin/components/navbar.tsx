"use client"

import { UserButton } from "@clerk/nextjs"
import Image from "next/image"

export function Navbar() {
  return (
    <>
      <header className="fixed inset-x-0 top-3 z-50 px-4 sm:px-6">
        <div className="mx-auto flex h-18 w-full max-w-300 items-center justify-between rounded-full border border-border/80 bg-background/95 px-4 py-10 shadow-lg shadow-black/5 backdrop-blur-xl sm:px-6 lg:px-8">
          <div className="flex items-center gap-3.5">
            {/* <div className="flex size-12 items-center justify-center rounded-xl bg-primary shadow-md shadow-primary/20"> */}
              <Image
                src="/logo.png"
                alt="PulseGrid"
                width={100}
                height={100}
                className="size-16 dark:invert mb-2"
              />
            {/* </div> */}
            <div className="flex items-center gap-3">
              <span className="font-heading text-lg font-bold">PulseGrid</span>
              <span className="hidden h-5 w-px bg-border sm:block" />
              <span className="hidden text-sm font-medium text-muted-foreground sm:block">
                Control room
              </span>
            </div>
          </div>

          <div className="flex items-center gap-4">
            <div className="hidden items-center gap-2 rounded-full border border-emerald-500/20 bg-emerald-500/5 px-3 py-1.5 sm:flex">
              <span className="relative flex size-2">
                <span className="absolute inline-flex size-full animate-ping rounded-full bg-emerald-500/50" />
                <span className="relative inline-flex size-2 rounded-full bg-emerald-500" />
              </span>
              <span className="text-xs font-medium text-emerald-700 dark:text-emerald-400">
                Ingestion active
              </span>
            </div>
            <UserButton />
          </div>
        </div>
      </header>
      <div aria-hidden="true" className="h-21" />
    </>
  )
}