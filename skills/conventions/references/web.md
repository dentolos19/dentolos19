# Web

Icons, search tags, and browser storage for websites. Private tools need only the icons, the default tags, and the storage rules.

## Icons

Keep one SVG logo, `icon.svg`, as the source and generate the other icons from it, so that only one file is ever edited. Put every file in `public/`. In a monorepo, use the web app's `public/`.

| File                   | Size                       | Purpose                                                 |
| ---------------------- | -------------------------- | ------------------------------------------------------- |
| `icon.svg`             | Any                        | Source and main tab icon, optionally with dark colors   |
| `favicon.ico`          | 16, 32, and 48 in one file | Direct requests and search results                      |
| `icon-192.png`         | 192x192                    | Search results and installed app                        |
| `icon.png`             | 512x512                    | Installed app                                           |
| `icon-maskable.png`    | 512x512                    | Installed app on Android                                |
| `apple-touch-icon.png` | 180x180                    | iOS home screens                                        |
| `preview.png`          | 1200x630                   | Link previews                                           |

- **Logo**: Draw `icon.svg` on a 512x512 canvas as one flat mark of two to four colors on a solid background with a corner radius of 112. Keep it readable at 16 px, without small text, thin lines, or shading. When the logo exists only as an image, redraw it.
- **Cropped Icons**: For `icon-maskable.png` and `apple-touch-icon.png`, use the same background without rounded corners, because Android and iOS crop the edges themselves. Scale the mark to 80% in the maskable icon and 90% in the Apple one.
- **Link Preview**: Match the [banner](documentation.md#banner) in `preview.png`, with the same background and logo, a small project name (34 px), and the home page's headline (72 px) below it. NYP Tech keeps its own design.
- **Links**: Link `favicon.ico`, `icon-192.png`, `icon.svg`, `apple-touch-icon.png`, and `site.webmanifest` from every page. Google does not support SVG favicons and recommends one larger than 48 px, so keep `icon-192.png` linked and not only in the manifest.
- **Manifest**: In `site.webmanifest`, set the name, short name, a `start_url` of `/`, the app's own theme and background colors, and `standalone` display. List `icon-192.png`, `icon.png`, and `icon-maskable.png`, the last with `"purpose": "maskable"`.
- **Desktop Apps**: For an `.ico` loaded through SDL or pygame, store plain bitmaps, largest first. PNGs inside it fail with `Unsupported ICO bitmap format`, and only the first image is used.

## Search

- **Default**: Every page is `noindex` until it opts in, so a new or private page never reaches search results by accident. Keep error pages, account pages, and user profiles `noindex`.
- **Public Pages**: Opt in only pages that anyone can open without an account. Give each one `index, follow, max-image-preview:large`, its own title and description, a canonical link, and a matching `og:url`.
- **Titles**: Use `<Page> | <App>`. The home page uses `<App>: <What It Does>` and adds `WebSite` structured data.
- **Link Previews**: Give every page Open Graph tags with `preview.png` and its alt text, and a `summary_large_image` Twitter card.
- **Robots**: In `public/robots.txt`, allow everything except `/api/` and link the sitemap. Do not block `noindex` pages there, because crawlers must open a page to see the tag.
- **Sitemap**: List every public page with a fixed address in `public/sitemap.xml`, and update it in the same change as the page. Leave out user-created pages whose address holds an ID.

## Implementation

- **TanStack Start**: Copy [seo.ts](../scripts/seo.ts) to `src/lib/seo.ts`, fill in `site`, and remove the helpers that the app does not use. Spread `siteMeta` and `siteLinks` into the root route's `head`. Use `homeHead` on the home page, `publicHead` on other public pages, and `pageHead` on the rest.
- **Other Frameworks**: Produce the same tags in the shared base template or build step, and keep the list of public pages in one place.

## Verification

Check the rendered HTML, not only the source: one public page has a single `index` robots tag and a canonical link, one private page has `noindex`, and every linked icon loads.

Some tools show icons from Google's favicon cache, which stays empty until Google crawls the site. When the files load correctly, do not change them to fix a missing icon there.

## Browser Storage

- **Names**: Use `<app>.<camelCaseName>` for local storage, session storage, and cookies, such as `printly.cart` or `logdog.accessToken`. Match the app's domain in lowercase without separators, such as `anywherefitness`. Put IDs and sub-parts after another dot, such as `facilix.chat.<id>`. +ONE keeps its `plusone:` names.
- **Libraries**: Set the name wherever the library allows it, such as `storageKey` in next-themes, and `modeStorageKey` and `colorSchemeStorageKey` in MUI, on both `ThemeProvider` and `InitColorSchemeScript`. Leave names that a library or service fixes, such as those of Clerk, Google Analytics, and Cloudflare.
- **Better Auth**: Set `advanced.cookies.session_token.name` to `<app>.sessionToken`, and `advanced.cookiePrefix` to `<app>` for its other cookies. Keep the `__Secure-` that it adds in front on HTTPS, because browsers then refuse the cookie unless it is sent securely.
- **Session Tokens**: Keep them in `HttpOnly`, `Secure`, `SameSite` cookies that the server sets, never in local storage. Reject changes and live connections from another origin on the server too, because `SameSite` treats every subdomain of a domain as the same site. Follow `src/lib/session.server.ts` in Logdog, or `SessionCookies.cs` and `SameOriginMiddleware.cs` in Printly.
- **Unused Values**: Do not store what nothing reads. The shadcn/ui sidebar writes a `sidebar_state` cookie by default, so remove that code unless the server reads it.
- **Renaming**: Move only data that people would miss, such as carts, progress, and chats, in one small file with a removal date. Let preferences reset and sign-ins end once instead of accepting both names.
