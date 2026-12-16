/** @type {import('next').NextConfig} */
const nextConfig = {
  reactStrictMode: true,
  // standalone output is used by Dockerfile.web; Vercel ignores it.
  output: 'standalone',
  images: {
    unoptimized: true,
  },
};

module.exports = nextConfig;

