import Link from "next/link"
import { SatLogo } from "@/components/brand/sat-logo"
import { SAT_LOGO } from "@/lib/brand/sat-logo-paths"
import { cn } from "@/lib/utils"

const GEOSEVILLA_URL = "https://geosevilla.org"

interface SatLockupLinkProps {
  /** Define la altura y la visibilidad del lockup: `className="hidden h-9 lg:block"`. */
  className?: string
}

const focusRing =
  "focus-visible:outline-none focus-visible:ring-2 focus-visible:ring-ring focus-visible:ring-offset-2 focus-visible:ring-offset-background"

/**
 * Lockup completo del SAT con dos enlaces: el logo lleva al inicio del SAT y la parte que dice
 * "geosevilla" lleva de vuelta a geosevilla.org. Los enlaces son hermanos (el segundo se superpone
 * al primero) porque un enlace no puede ir dentro de otro.
 */
export function SatLockupLink({ className }: SatLockupLinkProps) {
  const { x, y, width, height } = SAT_LOGO.geoBox
  const total = { width: SAT_LOGO.lockupWidth, height: SAT_LOGO.height }

  return (
    <div className={cn("relative w-fit", className)}>
      <Link href="/" className={cn("block h-full rounded-md", focusRing)}>
        <SatLogo variant="lockup" className="h-full" />
      </Link>
      <a
        href={GEOSEVILLA_URL}
        aria-label="GeoSevilla, volver a geosevilla.org"
        title="Volver a geosevilla.org"
        className={cn("absolute rounded-sm transition-colors hover:bg-foreground/10", focusRing)}
        style={{
          left: `${(x / total.width) * 100}%`,
          top: `${(y / total.height) * 100}%`,
          width: `${(width / total.width) * 100}%`,
          height: `${(height / total.height) * 100}%`,
        }}
      />
    </div>
  )
}
