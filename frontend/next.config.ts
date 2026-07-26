import type { NextConfig } from "next";

const flaskOrigin =
  process.env.FLASK_ORIGIN?.replace(/\/$/, "") ?? "http://127.0.0.1:8090";

const legacyApiPaths = [
  "health",
  "profile",
  "checkin",
  "next-step",
  "diagnostic",
  "answer-photo",
  "complete",
] as const;

const nextConfig: NextConfig = {
  poweredByHeader: false,
  // Photo grading is a real 30-70s CPU inference on this box. The default proxy
  // timeout for rewrites is 30s, which returned a 500 ("socket hang up",
  // ECONNRESET) while Flask went on to answer 200 forty seconds later -- the
  // learner saw an error for work that had actually succeeded. Sits just above
  // the Flask GEMMA_TIMEOUT of 180s so the backend is always the one that
  // decides to give up, not the proxy.
  experimental: {
    proxyTimeout: 185_000,
  },
  async rewrites() {
    return [
      {
        source: "/api/:path*",
        destination: `${flaskOrigin}/:path*`,
      },
      ...legacyApiPaths.map((path) => ({
        source: `/${path}`,
        destination: `${flaskOrigin}/${path}`,
      })),
    ];
  },
};

export default nextConfig;
