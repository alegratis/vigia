const LAYER_SLUGS = "deslizamientos|inundaciones|incendios|precipitacion|clima|sismologia|riesgo-compuesto|demografia"

/**
 * Dominios desde los que se puede entrar al área de administración. Next.js solo acepta una acción de
 * servidor (como el inicio de sesión) si su origen coincide con el host que la recibe, así que cuando la
 * app se sirve detrás de otro dominio o de un proxy hay que declararlo aquí. Se listan los hosts exactos
 * en vez de un comodín para no confiar en subdominios que no controlamos.
 */
const TRUSTED_DOMAINS = ["geosevilla.org", "geosevillavalle.org"]
const TRUSTED_ORIGINS = TRUSTED_DOMAINS.flatMap((domain) => [domain, `www.${domain}`, `sat.${domain}`])

/** @type {import('next').NextConfig} */
const nextConfig = {
  typescript: {
    ignoreBuildErrors: true,
  },
  experimental: {
    serverActions: {
      allowedOrigins: TRUSTED_ORIGINS,
    },
  },
  images: {
    unoptimized: true,
  },
  async redirects() {
    return [
      { source: "/laboratorio", destination: "/", permanent: true },
      { source: `/:slug(${LAYER_SLUGS})`, destination: "/?layers=:slug", permanent: true },
      { source: `/maps/:slug(${LAYER_SLUGS})`, destination: "/?layers=:slug", permanent: true },
      { source: "/inundaciones/:slug", destination: "/?layers=inundaciones", permanent: true },
    ]
  },
}

export default nextConfig
