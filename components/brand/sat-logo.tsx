import { SAT_LOGO } from "@/lib/brand/sat-logo-paths"
import { cn } from "@/lib/utils"

interface SatLogoProps {
  /** `lockup` suma el divisor, "Sistema de Alertas Tempranas" y "geosevilla"; `wordmark` es solo "SAT.". */
  variant?: "lockup" | "wordmark"
  className?: string
}

const LABEL = "SAT, Sistema de Alertas Tempranas de GeoSevilla"

/**
 * Logotipo tipográfico del SAT, dibujado con trazados vectoriales (los mismos que
 * `public/brand/sat-*.svg`) y los colores del tema, así que sigue el modo claro y oscuro solo.
 * El tamaño se controla con la altura: `className="h-8"`.
 */
export function SatLogo({ variant = "lockup", className }: SatLogoProps) {
  const width = variant === "lockup" ? SAT_LOGO.lockupWidth : SAT_LOGO.wordmarkWidth

  return (
    <svg
      viewBox={`0 0 ${width} ${SAT_LOGO.height}`}
      role="img"
      aria-label={LABEL}
      className={cn("block h-8 w-auto shrink-0", className)}
    >
      <path d={SAT_LOGO.letters} className="fill-foreground" />
      <path d={SAT_LOGO.dot} className="fill-signal" />
      {variant === "lockup" && (
        <>
          <rect x={SAT_LOGO.dividerX} y={4} width={1} height={32} className="fill-border" />
          <path d={SAT_LOGO.label} className="fill-muted-foreground" />
          <path d={SAT_LOGO.geo} className="fill-foreground" />
          <path d={SAT_LOGO.sevilla} className="fill-primary" />
        </>
      )}
    </svg>
  )
}
