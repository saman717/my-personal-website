$utf8NoBom = New-Object System.Text.UTF8Encoding $false

[System.IO.File]::WriteAllText("$PWD\docs\roadmap.md", @'
# Project Progress Log & Roadmap

This document tracks **what** has been completed (outcomes only, not implementation details) and **what** comes next. For known bugs and performance warnings, see `docs/bugs.md`.

## Current State

- **Active Focus:** Testing pipeline is live and passing. Ready to begin Phase 2 (Next.js 16 `cacheComponents` migration).
- **Quality Gates Active:** TypeScript (`tsc`), Vitest (`npm test`), Playwright E2E (`npm run test:e2e`), and production build (`npm run build`).

---

## Completed Milestones

### 1. Dynamic Portfolio Stats & Cache Centralization
- Replaced the hardcoded `+15` / `+۱۵` project count on About pages with dynamic, cached database queries.
- Fixed the Admin Dashboard portfolio form redirect / skeleton lock issue.
- Centralized portfolio cache purging into `invalidatePortfolioCache` inside `src/actions/admin-portfolio.ts`.

### 2. Local Tooling & Documentation Baseline
- Added `apply_patch.py` for atomic code edits with automatic rollback on failure.
- Added `.claude/` and `patch.txt` to `.gitignore` to keep local tooling out of git history.
- Created `docs/bugs.md` to track confirmed active bugs, image warnings, and technical debt.

### 3. DevOps Testing Pipeline & Mandatory Gates
- Installed and configured **Vitest** (+ Testing Library + `jsdom`) for unit/integration tests.
  - Added cache-invalidation tests for `admin-portfolio` actions (`5/5` passing).
- Installed and configured **Playwright** for E2E smoke tests using locally installed Chrome (no separate Chromium download locally; standard Chromium in CI).
  - Added smoke/regression tests for `/fa/about`, `/en/about`, and `/en/portfolio` (`3/3` passing).
- Updated `apply_patch.py` to enforce `npx tsc --noEmit` and `npm test` automatically (plus `npm run build` with `--build`).
- Added mandatory testing policy rules to `CLAUDE.md`, `AGENTS.md`, and `README.md`.
- Created `docs/testing/overview.md` documenting test layers, configs, and conventions.

---

## Next Steps (Roadmap)

### Phase 2 — Next.js 16 `'use cache'` & `cacheComponents: true`
- **Goal:** Complete the migration from `unstable_cache` to Next.js 16 Cache Components (PPR model).
- **Scope:**
  1. Re-enable `cacheComponents: true` in `next.config.ts` on branch `feat/nextjs16-use-cache-migration`.
  2. Remove `export const dynamic = 'force-dynamic'` from `src/app/[locale]/admin/portfolio/page.tsx`.
  3. Refactor `src/lib/queries/projects.ts` from `unstable_cache` to `'use cache'` + `cacheTag` + `cacheLife`.
  4. Wrap uncached dynamic data accesses in `<Suspense>` boundaries (starting with `/[locale]/portfolio/[slug]`) until `npm run build` passes cleanly.
  5. Re-run all quality gates (`npm run test:all` + `npm run test:e2e`) and update `docs/bugs.md` and `docs/portfolio/queries.md`.

### Backlog (Tracked in `docs/bugs.md`)
- Fix duplicate top-level `"booking"` key in `messages/fa.json` and `messages/en.json`.
- Fix typo in Persian experience timeline date (`۲۰box — حال`).
- Fix invalid root-domain image URL warning on admin portfolio edit.
- Add missing responsive `sizes` props to `<Image fill />` usages.
'@, $utf8NoBom)