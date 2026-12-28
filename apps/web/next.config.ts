import type { NextConfig } from "next";

const nextConfig: NextConfig = {
  reactStrictMode: true,
  // Day 8: standalone output so the web Docker image ships only the
  // traced server + static assets, not the full node_modules tree.
  output: "standalone",
};

export default nextConfig;
