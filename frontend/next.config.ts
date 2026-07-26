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
