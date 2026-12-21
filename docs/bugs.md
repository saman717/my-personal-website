# Known Bugs & Technical Debt

This document tracks confirmed bugs, warnings, and planned architectural migrations across the codebase.

## Active Bugs

### 1. Duplicate `"booking"` key in i18n message files
- **Files:** `messages/fa.json`, `messages/en.json`
- **Impact:** The top-level `"booking"` object is defined twice in both JSON files. The second definition silently overwrites the first, causing keys like `selectDate`, `selectTime`, and `bookingDetails` to be lost.
- **Fix:** Merge both `"booking"` blocks into a single object in both locale files.

### 2. Typo in Persian experience timeline date
- **File:** `messages/fa.json` (`AboutPage.ExperienceTimeline.items[0].date`)
- **Current value:** `"۲۰box — حال"`
- **Fix:** Replace with `"۲۰۲۳ — حال"` (or `"۱۴۰۲ — حال"`).

### 3. Invalid image resource URL on admin portfolio edit
- **Symptom:** Console error `The requested resource isn't a valid image for https://samankhoshnoud.ir/ received null`.
- **Impact:** Unnecessary failed image request in `next/image` optimizer.
- **Fix:** Audit image URL fallback/validation in portfolio components so root domain or empty URLs are not passed to `<Image />`.

## Performance Warnings

### 4. Missing `sizes` prop on `next/image` with `fill`
- **Files:** Home hero (`/images/Man_1.jpg`) and portfolio project cards/edit images (Supabase storage URLs).
- **Impact:** Browser downloads larger-than-needed image variants, hurting LCP and bandwidth.
- **Fix:** Add responsive `sizes` attributes (e.g., `sizes="(max-width: 768px) 100vw, 50vw"`) to all `<Image fill />` usages.

## Technical Debt

### 5. Migrate portfolio caching from `unstable_cache` to Next.js 16 `'use cache'`
- **Files:** `next.config.ts`, `src/lib/queries/projects.ts`
- **Context:** Currently all portfolio caching is isolated in `src/lib/queries/projects.ts` using `unstable_cache` + `PORTFOLIO_CACHE_TAG`.
- **Next step:** Enable `cacheComponents: true` in `next.config.ts` on a dedicated branch, verify compatibility with `next-intl` and dynamic routes (`admin`, `booking`), and migrate `projects.ts` to `'use cache'` + `cacheTag` + `cacheLife`.    