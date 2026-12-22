"use client"

import Image from "next/image"
import { motion } from "motion/react"
import {
  Activity,
  Cloud,
  Cpu,
  Database,
  Laptop,
  Layers3,
  Smartphone,
} from "lucide-react"
import { useEffect, useState } from "react"

export function AuthInfoPanel() {
  const [device, setDevice] = useState<"phone" | "laptop">("phone")

  useEffect(() => {
    const interval = window.setInterval(() => {
      setDevice((current) => (current === "phone" ? "laptop" : "phone"))
    }, 2600)
    return () => window.clearInterval(interval)
  }, [])

  const isPhone = device === "phone"

  return (
    <div className="flex h-full w-full max-w-4xl flex-col justify-center py-8">
      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, ease: [0.16, 1, 0.3, 1] }}
        className="mb-5 flex items-center gap-4"
      >
        <Image
          src="/logo.png"
          alt="PulseGrid"
          width={76}
          height={76}
          className="size-18 dark:invert"
        />
        <div>
          <p className="font-heading text-3xl font-semibold tracking-tight">
            PulseGrid
          </p>
          <p className="mt-1 text-sm text-muted-foreground">
            Information aggregation system
          </p>
        </div>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, y: 16 }}
        animate={{ opacity: 1, y: 0 }}
        transition={{ duration: 0.55, delay: 0.08, ease: [0.16, 1, 0.3, 1] }}
      >
        <span className="inline-flex items-center gap-2 rounded-full border border-primary/15 bg-background/70 px-3 py-1.5 text-xs font-medium text-primary backdrop-blur">
          <motion.span
            animate={{ scale: [1, 1.35, 1], opacity: [1, 0.55, 1] }}
            transition={{ duration: 2, repeat: Infinity }}
            className="size-2 rounded-full bg-primary"
          />
          PulseGrid control room
        </span>
        <h2 className="mt-4 max-w-xl font-heading text-4xl font-semibold leading-tight tracking-tight">
          Keep every source, scope, and signal moving.
        </h2>
        <p className="mt-2 max-w-lg text-sm leading-6 text-muted-foreground">
          Monitor coverage, review collections, and manage the PulseGrid
          ingestion workspace from one control room.
        </p>
      </motion.div>

      <motion.div
        initial={{ opacity: 0, scale: 0.97, y: 20 }}
        animate={{ opacity: 1, scale: 1, y: 0 }}
        transition={{ duration: 0.65, delay: 0.16, ease: [0.16, 1, 0.3, 1] }}
        className="mt-6 overflow-hidden rounded-xl border border-white/10 bg-[#111827]/95 text-white shadow-[0_30px_70px_rgba(67,56,202,0.25)] ring-1 ring-violet-200/20"
      >
        <div className="flex h-10 items-center justify-between border-b border-white/10 bg-white/[0.025] px-4">
          <div className="flex items-center gap-1.5">
            <span className="size-2.5 rounded-full bg-red-400/80" />
            <span className="size-2.5 rounded-full bg-amber-400/80" />
            <span className="size-2.5 rounded-full bg-emerald-400/80" />
          </div>
          <div className="flex items-center gap-2 text-[10px] font-medium text-muted-foreground">
            <span className="size-1.5 rounded-full bg-emerald-500" />
            Ingestion active
          </div>
        </div>

        <div className="grid grid-cols-[72px_1fr]">
          <aside className="border-r border-white/10 bg-white/[0.025] p-2.5">
            <div className="grid size-9 place-items-center rounded-lg bg-primary text-primary-foreground">
              <Layers3 className="size-4" />
            </div>
            <div className="mt-5 space-y-3">
              {[0, 1, 2, 3].map((item) => (
                <motion.div
                  key={item}
                  animate={{ opacity: item === 0 ? [0.45, 1, 0.45] : 0.45 }}
                  transition={{ duration: 2.4, repeat: Infinity }}
                  className={`h-1.5 rounded-full ${item === 0 ? "w-10 bg-violet-400" : "w-8 bg-white/20"}`}
                />
              ))}
            </div>
          </aside>

          <div className="p-4">
            <div className="flex items-end justify-between">
              <div>
                <p className="text-[10px] font-medium text-muted-foreground">
                  Control room
                </p>
                <p className="mt-1 font-heading text-lg font-semibold">
                  Workspace overview
                </p>
              </div>
              <motion.div
                animate={{ scale: [1, 1.06, 1] }}
                transition={{ duration: 2.8, repeat: Infinity }}
                className="rounded-md bg-primary px-3 py-1.5 text-[10px] font-medium text-primary-foreground"
              >
                Add source
              </motion.div>
            </div>

            <div className="mt-3 grid grid-cols-3 gap-2.5">
              {[
                { label: "Sources", value: "24", icon: Database },
                { label: "Collections", value: "8.4k", icon: Layers3 },
                { label: "Signals", value: "99.8%", icon: Activity },
              ].map((metric) => (
                <div
                  key={metric.label}
                  className="rounded-lg border border-white/10 bg-white/[0.055] p-3"
                >
                  <metric.icon className="size-3.5 text-violet-300" />
                  <p className="mt-2 font-heading text-lg font-semibold">
                    {metric.value}
                  </p>
                  <p className="text-[9px] text-muted-foreground">
                    {metric.label}
                  </p>
                </div>
              ))}
            </div>

            <div className="mt-3 grid grid-cols-[1.55fr_1fr] gap-2.5">
              <div className="h-32 rounded-lg border border-white/10 bg-white/[0.045] p-3">
                <div className="flex items-center justify-between">
                  <p className="text-[10px] font-medium">Signal volume</p>
                  <p className="text-[9px] text-emerald-400">+12.4%</p>
                </div>
                <div className="mt-3 flex h-20 items-end gap-2">
                  {[42, 55, 38, 72, 61, 86, 68, 94, 76].map((height, index) => (
                    <motion.div
                      key={index}
                      initial={{ height: 8 }}
                      animate={{ height: `${height}%` }}
                      transition={{ duration: 0.5, delay: index * 0.05 }}
                      className="flex-1 rounded-t-sm bg-primary/65"
                    />
                  ))}
                </div>
              </div>

              <div className="h-32 rounded-lg border border-white/10 bg-white/[0.045] p-3">
                <p className="text-[10px] font-medium">Source health</p>
                <div className="mt-3 space-y-2.5">
                  {[
                    ["Feeds", "92%"],
                    ["APIs", "86%"],
                    ["Databases", "98%"],
                  ].map(([name, value]) => (
                    <div key={name}>
                      <div className="flex justify-between text-[8px] text-muted-foreground">
                        <span>{name}</span>
                        <span>{value}</span>
                      </div>
                      <div className="mt-1 h-1 overflow-hidden rounded-full bg-white/10">
                        <motion.div
                          initial={{ width: 0 }}
                          animate={{ width: value }}
                          transition={{ duration: 1, delay: 0.4 }}
                          className="h-full rounded-full bg-violet-400"
                        />
                      </div>
                    </div>
                  ))}
                </div>
              </div>
            </div>

            <div className="relative mt-3 h-24 overflow-hidden rounded-lg border border-white/10 bg-black/10">
              <div className="absolute inset-x-[12%] top-1/2 h-px bg-primary/25" />
              {[0, 1, 2].map((item) => (
                <motion.span
                  key={item}
                  initial={{ left: "18%", opacity: 0 }}
                  animate={{ left: ["18%", "78%"], opacity: [0, 1, 0] }}
                  transition={{
                    duration: 2.2,
                    delay: item * 0.65,
                    repeat: Infinity,
                  }}
                  className="absolute top-1/2 size-1.5 rounded-full bg-primary"
                />
              ))}

              <motion.div
                animate={{ y: [0, -4, 0] }}
                transition={{ duration: 3, repeat: Infinity }}
                className="absolute left-3 top-1/2 grid size-14 -translate-y-1/2 place-items-center rounded-xl border border-white/10 bg-slate-800"
              >
                <Cloud className="size-5 text-primary" />
              </motion.div>

              <motion.div
                animate={{ scale: [1, 1.06, 1] }}
                transition={{ duration: 2.4, repeat: Infinity }}
                className="absolute left-[45%] top-1/2 grid size-14 -translate-x-1/2 -translate-y-1/2 place-items-center rounded-xl border border-violet-400/40 bg-slate-800 shadow-[0_0_24px_rgba(139,92,246,0.35)]"
              >
                <Cpu className="size-6 text-primary" />
              </motion.div>

              <motion.div
                layout
                animate={{
                  width: isPhone ? 36 : 58,
                  height: isPhone ? 52 : 38,
                  borderRadius: isPhone ? 8 : 6,
                }}
                transition={{ type: "spring", stiffness: 120, damping: 18 }}
                className="absolute right-5 top-1/2 grid -translate-y-1/2 place-items-center border-2 border-white/15 bg-slate-800"
              >
                {isPhone ? (
                  <Smartphone className="size-5 text-primary" />
                ) : (
                  <Laptop className="size-6 text-primary" />
                )}
              </motion.div>
            </div>
          </div>
        </div>
      </motion.div>
    </div>
  )
}
