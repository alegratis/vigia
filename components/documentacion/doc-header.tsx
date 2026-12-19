import Link from "next/link"
import { ArrowLeft } from "lucide-react"
import { SatLogo } from "@/components/brand/sat-logo"
import { ThemeToggle } from "@/components/theme-toggle"
import { BetaBadge } from "@/components/beta-badge"

/**
 * Minimal header for the standalone /documentacion page. This route opens
 * in a normal new browser tab since documentation is long-form, scrollable
 * content the reader may want to print, bookmark, or zoom, so it keeps full
 * browser UI and gets its own lightweight header.
 */
interface DocHeaderProps {
  subtitle?: string
  backHref?: string
  backLabel?: string
}

export function DocHeader({
  subtitle = "Documentación",
  backHref = "/",
  backLabel = "Volver al SAT",
}: DocHeaderProps) {
  return (
    <header className="sticky top-0 z-40 border-b border-border bg-background/80 backdrop-blur">
      <div className="mx-auto flex h-16 max-w-6xl items-center justify-between px-4 sm:px-6">
        <div className="flex items-center gap-3">
          <SatLogo variant="wordmark" className="h-7" />
          <span aria-hidden="true" className="h-6 w-px bg-border" />
          <span className="text-sm text-muted-foreground">{subtitle}</span>
        </div>

        <div className="flex items-center gap-1">
          <BetaBadge className="mr-1 hidden sm:inline" />
          <Link
            href={backHref}
            className="inline-flex items-center gap-1.5 rounded-md px-3 py-2 text-sm font-medium text-muted-foreground transition-colors hover:bg-accent hover:text-foreground focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"
          >
            <ArrowLeft className="size-4" aria-hidden="true" />
            <span className="hidden sm:inline">{backLabel}</span>
            <span className="sr-only sm:hidden">{backLabel}</span>
          </Link>
          <ThemeToggle />
        </div>
      </div>
    </header>
  )
}
