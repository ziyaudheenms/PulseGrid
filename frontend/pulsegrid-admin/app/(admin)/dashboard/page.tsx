import { Navbar } from "@/components/navbar"
import { DashboardWelcome } from "@/components/dashboard-welcome"
import { DashboardActions } from "@/components/dashboard-actions"

export default function DashboardPage() {
  return (
    <div className="min-h-screen bg-muted/30 text-foreground border">
      <Navbar />

      <main className="mx-auto max-w-360 px-4 pt-8 pb-12 sm:px-6 sm:pt-10 lg:px-8">
        <nav aria-label="Breadcrumb" className="dashboard-reveal mb-3">
          <ol className="flex items-center gap-2 text-xs font-medium text-foreground">
            <li aria-current="page">Dashboard</li>
          </ol>
        </nav>

        <DashboardWelcome />
        <DashboardActions />
      </main>
    </div>
  )
}
