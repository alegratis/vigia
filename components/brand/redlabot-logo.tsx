import { cn } from "@/lib/utils"

interface RedLabotLogoProps {
  className?: string
}

const MASK = "url(/brand/redlabot-mask.png)"

/**
 * Logo de RED LabOT en una sola tinta: el PNG es una máscara y el color lo da `currentColor`, así
 * que sigue el tema (y el color del texto del contenedor) igual que en geosevilla.org.
 * El tamaño se controla con la altura: `className="h-9"`.
 */
export function RedLabotLogo({ className }: RedLabotLogoProps) {
  return (
    <span
      role="img"
      aria-label="RED LabOT"
      className={cn("block aspect-[212/95] h-9 bg-current", className)}
      style={{
        maskImage: MASK,
        WebkitMaskImage: MASK,
        maskRepeat: "no-repeat",
        WebkitMaskRepeat: "no-repeat",
        maskSize: "contain",
        WebkitMaskSize: "contain",
        maskPosition: "left center",
        WebkitMaskPosition: "left center",
      }}
    />
  )
}
