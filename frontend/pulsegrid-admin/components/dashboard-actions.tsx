import Image from "next/image"
import Link from "next/link"
import {
  ArrowRight,
  ArrowUpRight,
  Check,
  FileText,
  Layers,
  List,
  Plus,
} from "lucide-react"

const dashboardActions = [
  {
    title: "Add a source",
    description: "Bring a new publication into your coverage.",
    href: "/sources",
    icon: Plus,
    iconClass: "bg-sky-500/10 text-sky-700",
    illustration: "source",
    layout: "dashboard-action-featured",
    action: "Start setup",
  },
  {
    title: "Source directory",
    description: "Browse configured publications.",
    href: "/sources/list",
    icon: List,
    iconClass: "bg-emerald-500/10 text-emerald-700",
    illustration: "directory",
    layout: "",
    action: "Browse sources",
  },
  {
    title: "Finalized collections",
    description: "Explore completed story collections.",
    href: "/finalCollections",
    icon: Layers,
    iconClass: "bg-fuchsia-500/10 text-fuchsia-700",
    illustration: "collections",
    layout: "",
    action: "View collections",
  },
]

function ActionArtwork({ illustration }: { illustration: string }) {
  if (illustration === "source") {
    return (
      <div className="dashboard-action-art dashboard-action-art-source" aria-hidden="true">
        <div className="source-art-stack-card">
          <span className="source-art-stack-header">
            <i />
            <b />
          </span>
          <span className="source-art-stack-line source-art-stack-line-wide" />
          <span className="source-art-stack-line" />
          <span className="source-art-stack-line source-art-stack-line-short" />
        </div>
        <Image
          src="/add.png"
          alt=""
          fill
          sizes="(max-width: 639px) 90vw, 42vw"
          className="source-art-image"
        />
      </div>
    )
  }

  if (illustration === "directory") {
    return (
      <div className="dashboard-action-art dashboard-action-art-directory" aria-hidden="true">
        <div className="directory-art-window">
          <div className="directory-art-top"><i /><i /><i /></div>
          {[0, 1, 2].map((row) => (
            <div className="directory-art-row" key={row}>
              <span className={`directory-art-dot directory-art-dot-${row}`} />
              <span className="directory-art-row-line" />
              <span className="directory-art-row-mark" />
            </div>
          ))}
        </div>
      </div>
    )
  }

  return (
    <div className="dashboard-action-art dashboard-action-art-collections" aria-hidden="true">
      <div className="collection-art-sheet collection-art-sheet-back" />
      <div className="collection-art-sheet collection-art-sheet-front">
        <span className="collection-art-label">COLLECTION</span>
        <span className="collection-art-title" />
        <span className="collection-art-line" />
        <span className="collection-art-line collection-art-line-short" />
        <FileText />
      </div>
      <span className="collection-art-check"><Check /></span>
    </div>
  )
}

export function DashboardActions() {
  return (
    <section className="-mx-4 mt-7 sm:-mx-6 lg:-mx-8">
      <div className="dashboard-action-grid">
        {dashboardActions.map((action, index) => {
          const Icon = action.icon
          const delayClass = [
            "dashboard-reveal-delay-1",
            "dashboard-reveal-delay-2",
            "dashboard-reveal-delay-3",
          ][index]

          return (
            <Link
              key={action.href}
              href={action.href}
              className={`group dashboard-action-card ${action.layout} dashboard-reveal ${delayClass} focus-visible:ring-2 focus-visible:ring-ring focus-visible:outline-none`}
            >
              <div className="dashboard-action-copy">
                <span className={`dashboard-action-icon ${action.iconClass}`}>
                  <Icon className="size-5" />
                </span>
                <div className="mt-4">
                  <h3 className="font-heading text-lg font-semibold">
                    {action.title}
                  </h3>
                  <p className="mt-1 max-w-xs text-sm leading-5 text-muted-foreground">
                    {action.description}
                  </p>
                </div>
                <span className="dashboard-action-link">
                  {action.action}
                  <ArrowUpRight className="size-4 transition-transform duration-200 group-hover:-translate-y-0.5 group-hover:translate-x-0.5" />
                </span>
              </div>
              <ActionArtwork illustration={action.illustration} />
              <ArrowRight className="dashboard-action-arrow" />
            </Link>
          )
        })}
      </div>
    </section>
  )
}