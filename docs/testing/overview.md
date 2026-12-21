# Testing & Quality Gates

This document describes the automated testing architecture, quality gates, and conventions for this repository.

## Testing Pyramid & Quality Gates

| Gate | Tool | Command | Scope |
|------|------|---------|-------|
| 1. Static Check | TypeScript (`tsc`) | `npx tsc --noEmit` | Type safety across app and tests |
| 2. Unit / Integration | Vitest + Testing Library | `npm test` | Server action logic, cache invalidation, queries, helpers, components |
| 3. E2E | Playwright | `npm run test:e2e` | Critical browser flows against `http://localhost:3000` |
| 4. Production Build | Next.js (`webpack`) | `npm run build` | Bundle, route generation, SSR/SSG validation |

Run Gates 1, 2, and 4 together with:

```bash
npm run test:all
```

> `npm run test:e2e` is intentionally kept separate because Playwright boots `npm run dev` via `webServer` (takes ~30–40s). Run it explicitly before merging critical UI/routing changes.

## Configuration Files

- `vitest.config.ts` — Uses `jsdom`, `@vitejs/plugin-react-swc` (avoids Babel 7/8 peer conflict with `@svgr/webpack`), `vite-tsconfig-paths`, and `include: ['src/**/*.{test,spec}.{ts,tsx}']` (excludes `e2e/`).
- `vitest.setup.ts` — Loads `@testing-library/jest-dom/vitest`.
- `playwright.config.ts` — Targets `testDir: './e2e'`. Uses locally installed Google Chrome (`channel: 'chrome'`) outside CI to avoid downloading a separate Chromium binary, and default Playwright Chromium when `CI` is set. Reuses an existing dev server locally (`reuseExistingServer: !process.env.CI`).

## Current Test Coverage

- `src/actions/__tests__/admin-portfolio.test.ts` — Verifies that `toggleProjectStatus`, `deleteProject`, `updateImageAlt`, `updateTechnology`, and `deleteTechnology` call `revalidateTag(PORTFOLIO_CACHE_TAG, 'max')` and revalidate `/[locale]`, `/[locale]/about`, `/[locale]/portfolio`, and `/[locale]/admin/portfolio`.
- `e2e/public-smoke.spec.ts` — Verifies HTTP 200 and absence of hardcoded `+15` / `+۱۵` on `/fa/about` and `/en/about`, plus HTTP 200 on `/en/portfolio`.

## Conventions for New Features & Bug Fixes

1. **Unit/Integration tests live under `src/**/__tests__/*.test.ts(x)`** (or colocated `*.test.ts(x)` / `*.spec.ts(x)`).
2. **Mock boundaries, not business logic:** For Server Actions, mock `next/cache` and `@/db` so tests stay fast and isolated from Supabase.
3. **E2E tests live under `e2e/*.spec.ts`:** Add regression coverage for any routing, redirect, or form submission flow bug fixed in production.
4. **Atomic patch enforcement (`apply_patch.py`):** Running `python apply_patch.py` automatically runs `npx tsc --noEmit` and `npm test` (plus `npm run build` with `--build`) and rolls back all modified files if any gate fails. Pass `--no-check` only for documentation-only patches.

## Troubleshooting Notes

- **Corrupted `.next/dev/types/` on Windows:** If `tsc --noEmit` reports syntax errors inside `.next/dev/types/` (typically after interrupting `next dev` mid-write), stop any running dev server and regenerate types:
  ```powershell
  Remove-Item -Recurse -Force .next
  npx next typegen
  ```
- **Missing `@types/node` compatibility:** `vitest@5` requires `@types/node@^22`; keep devDependencies aligned when upgrading test packages.