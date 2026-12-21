import { defineConfig, type Plugin } from "vite";

// SITE_URL (canonical link and og:image) defaults to the intended Cloudflare Pages project; override it at deploy.
const SITE_URL = (process.env.SITE_URL ?? "https://rango-every-step-retrieval.pages.dev/").replace(/\/?$/, "/");

function siteUrl(): Plugin {
  return {
    name: "site-url",
    transformIndexHtml: {
      order: "post",
      handler(html, ctx) {
        // preload the two Latin faces so text is not re-laid out when they arrive (layout shift)
        const fonts = Object.keys(ctx.bundle ?? {}).filter((f) => /(literata|martian-mono)-latin-wght-normal-.*\.woff2$/.test(f));
        const links = fonts.map((f) => `<link rel="preload" href="./${f}" as="font" type="font/woff2" crossorigin>`).join("\n  ");
        return html.replaceAll("%SITE_URL%", SITE_URL).replace("</head>", `  ${links}\n</head>`);
      },
    },
  };
}

export default defineConfig({
  base: process.env.SITE_BASE ?? "/",
  plugins: [siteUrl(), { name: "private-crawl-policy", generateBundle() { this.emitFile({type: "asset", fileName: "robots.txt", source: "User-agent: *\nDisallow: /\n"}); } }],
  build: { outDir: "dist", emptyOutDir: true, assetsInlineLimit: 0, rollupOptions: { input: { main: "index.html", notfound: "404.html" } } },
});
