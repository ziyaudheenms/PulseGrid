import { SignIn } from "@clerk/nextjs"
import { AuthInfoPanel } from "@/components/auth-info-panel"
import { AuthBackground } from "@/components/auth-background"

export default function SignInPage() {
  return (
    <main className="grid min-h-screen bg-background lg:grid-cols-[38%_62%]">
      <section className="flex min-h-screen flex-col border-r border-border bg-card px-6 py-7 sm:px-10 lg:px-16 xl:px-24">
        <div className="flex flex-1 items-center justify-center py-10">
          <div className="w-full max-w-xl">
            <SignIn
              appearance={{
                variables: {
                  colorPrimary: "#5850ec",
                  colorBackground: "var(--card)",
                  borderRadius: "0.625rem",
                  fontFamily: "var(--font-sans)",
                },
                elements: {
                  rootBox: "w-full",
                  cardBox: "w-full",
                  card: "w-full border-0 bg-transparent p-0 shadow-none",
                  header: "items-start text-left",
                  headerTitle:
                    "font-heading text-3xl font-semibold tracking-tight",
                  headerSubtitle: "mt-2 text-sm text-muted-foreground",
                  main: "gap-5",
                  socialButtonsBlockButton:
                    "h-11 border-border bg-background text-foreground shadow-none hover:bg-muted",
                  dividerLine: "bg-border",
                  dividerText: "text-muted-foreground",
                  formFieldLabel: "text-sm font-medium text-foreground",
                  formFieldInput:
                    "h-11 border-border bg-background text-foreground shadow-none",
                  formButtonPrimary:
                    "h-11 rounded-md bg-primary text-primary-foreground shadow-none hover:bg-primary/90",
                  footerAction:
                    "border-t-0 bg-transparent pt-2 text-sm text-muted-foreground",
                  footerActionLink: "font-medium text-primary",
                  identityPreview:
                    "border-border bg-background",
                  formFieldAction: "text-primary",
                  alert: "border-border",
                },
              }}
            />
          </div>
        </div>

        <p className="text-xs text-muted-foreground">
          © {new Date().getFullYear()} PulseGrid
        </p>
      </section>

      <section className="relative hidden overflow-hidden bg-[#eef0ff] pl-10 pr-16 lg:block xl:pr-24">
        <div className="absolute inset-0 bg-[radial-gradient(circle_at_82%_12%,rgba(99,102,241,0.28),transparent_28%),radial-gradient(circle_at_18%_82%,rgba(139,92,246,0.16),transparent_30%),linear-gradient(145deg,#f8f8ff_0%,#eceeff_58%,#f5f3ff_100%)]" />
        <AuthBackground />
        <div className="relative z-10 h-full">
          <AuthInfoPanel />
        </div>
      </section>
    </main>
  )
}
