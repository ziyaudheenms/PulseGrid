"use client"

import { motion } from "motion/react"

export function AuthBackground() {
  return (
    <div aria-hidden="true" className="pointer-events-none absolute inset-0 overflow-hidden">
      <div
        className="absolute inset-0 opacity-[0.18]"
        style={{
          backgroundImage:
            "linear-gradient(to right, var(--border) 1px, transparent 1px), linear-gradient(to bottom, var(--border) 1px, transparent 1px)",
          backgroundSize: "52px 52px",
          maskImage:
            "radial-gradient(circle at 55% 45%, black 15%, transparent 72%)",
        }}
      />

      <motion.div
        animate={{ x: [0, 38, 0], y: [0, -24, 0], scale: [1, 1.08, 1] }}
        transition={{ duration: 13, repeat: Infinity, ease: "easeInOut" }}
        className="absolute -right-24 top-[-8%] size-[34rem] rounded-full bg-primary/12 blur-[90px]"
      />
      <motion.div
        animate={{ x: [0, -30, 0], y: [0, 28, 0], scale: [1, 0.92, 1] }}
        transition={{ duration: 16, repeat: Infinity, ease: "easeInOut" }}
        className="absolute bottom-[-18%] left-[8%] size-[28rem] rounded-full bg-violet-400/10 blur-[100px]"
      />
      <motion.div
        animate={{ x: [0, 20, 0], y: [0, -18, 0], opacity: [0.22, 0.5, 0.22] }}
        transition={{ duration: 9, repeat: Infinity, ease: "easeInOut" }}
        className="absolute right-[18%] top-[38%] size-40 rounded-full bg-cyan-300/10 blur-[70px]"
      />

      {[0, 1, 2, 3, 4, 5, 6].map((particle) => (
        <motion.span
          key={particle}
          initial={{
            x: `${8 + particle * 13}%`,
            y: `${18 + (particle % 4) * 18}%`,
            opacity: 0,
          }}
          animate={{
            y: [
              `${18 + (particle % 4) * 18}%`,
              `${10 + ((particle + 2) % 5) * 17}%`,
            ],
            opacity: [0, 0.55, 0],
          }}
          transition={{
            duration: 5 + (particle % 3),
            delay: particle * 0.65,
            repeat: Infinity,
            ease: "easeInOut",
          }}
          className="absolute size-1 rounded-full bg-primary/70 shadow-[0_0_10px_var(--primary)]"
        />
      ))}

      <motion.div
        animate={{ rotate: [0, 360] }}
        transition={{ duration: 55, repeat: Infinity, ease: "linear" }}
        className="absolute right-[8%] top-[12%] size-36 rounded-full border border-primary/10"
      >
        <span className="absolute left-1/2 top-[-3px] size-1.5 -translate-x-1/2 rounded-full bg-primary/60" />
      </motion.div>
    </div>
  )
}
