# Web

## Icons

Keep `icon.svg` as the single source and generate all other icons into `public/` (the web app's `public/` in monorepos).

| File                   | Size                       | Purpose                                               |
| ---------------------- | -------------------------- | ----------------------------------------------------- |
| `icon.svg`             | Any                        | Source and main tab icon, optionally with dark colors |
| `favicon.ico`          | 16, 32, and 48 in one file | Direct requests and search results                    |
| `icon-192.png`         | 192x192                    | Search results and installed app                      |
| `icon.png`             | 512x512                    | Installed app                                         |
| `icon-maskable.png`    | 512x512                    | Installed app on Android                              |
| `apple-touch-icon.png` | 180x180                    | iOS home screens                                      |
| `preview.png`          | 1200x630                   | Link previews                                         |

- **Logo**: Draw `icon.svg` on a 512x512 canvas — one flat mark (2–4 colors) on a solid background with corner radius 112, legible at 16 px (no small text, thin lines, or shading). Redraw raster-only logos.
- **Cropped Icons**: Use the same solid background with square corners (OSes crop edges); scale the mark to 80% in `icon-maskable.png` and 90% in `apple-touch-icon.png`.
- **Link Preview**: Match the [banner](documentation.md#banner) in `preview.png` (same background and logo), with a 34 px project name and 72 px home headline below.
- **Links**: Link `favicon.ico`, `icon-192.png`, `icon.svg`, `apple-touch-icon.png`, and `site.webmanifest` on every page (keep `icon-192.png` linked directly since Google ignores SVG favicons and wants >48 px).
- **Manifest**: In `site.webmanifest`, set `name`, `short_name`, `start_url: "/"`, theme/background colors, `display: "standalone"`, and icons `icon-192.png`, `icon.png`, and `icon-maskable.png` (`"purpose": "maskable"`).
- **Desktop `.ico`**: For SDL/pygame, store plain bitmaps largest first (PNG frames fail with `Unsupported ICO bitmap format` and only the first image loads).

## Search

- **Default**: Set `noindex` on every page by default (especially error, account, and profile pages) so private pages never get indexed by accident.
- **Public Pages**: Opt in only unauthenticated public pages with `index, follow, max-image-preview:large`, unique title/description, canonical link, and matching `og:url`.
- **Titles**: `<Page> | <App>`; home page uses `<App>: <What It Does>` plus `WebSite` structured data.
- **Link Previews**: Include Open Graph tags (`preview.png` + alt text) and `summary_large_image` Twitter card on every page.
- **Robots**: In `public/robots.txt`, allow everything except `/api/` and link the sitemap; never block `noindex` pages (crawlers must read the tag).
- **Sitemap**: List every fixed-URL public page in `public/sitemap.xml` (omit ID-based user pages) and update it alongside page changes.

## Implementation

- **TanStack Start**: Copy [seo.ts](../examples/seo.ts) to `src/lib/seo.ts`, configure `site`, remove unused helpers, spread `siteMeta`/`siteLinks` in the root route `head`, and use `homeHead`, `publicHead`, or `pageHead`.
- **Other Frameworks**: Emit the same tags in the base template or build step with one central list of public pages.

## Verification

- Verify rendered HTML (not just source): one public page has a single `index` robots tag and canonical link, one private page has `noindex`, and all linked icons load.
- Ignore empty results from Google's favicon cache when files load properly; it updates only after Google crawls.

## Browser Storage

- **Names**: Use `<app>.<camelCaseName>` (lowercase domain without separators, such as `acmeshop`, e.g., `acme.cart`, `acme.accessToken`, `acme.chat.<id>`) for local storage, session storage, and cookies.
- **Libraries**: Configure custom names where supported (`storageKey` in next-themes; `modeStorageKey` and `colorSchemeStorageKey` on both `ThemeProvider` and `InitColorSchemeScript` in MUI); leave fixed third-party names (Clerk, Google Analytics, Cloudflare) alone.
- **Better Auth**: Set `advanced.cookies.session_token.name` to `<app>.sessionToken` and `advanced.cookiePrefix` to `<app>`, keeping `__Secure-` on HTTPS.
- **Session Tokens**: Store only in server-set `HttpOnly`, `Secure`, `SameSite` cookies (never local storage), and reject cross-origin mutations and live connections server-side (`SameSite` treats subdomains as same site).
- **Unused Values**: Remove storage writes nothing reads (such as shadcn/ui's default `sidebar_state` cookie).
- **Renaming**: Migrate only user-valued data (carts, progress, chats) via one small file with a removal date; let preferences reset and sign-ins expire once.
