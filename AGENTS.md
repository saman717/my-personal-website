<!-- BEGIN:nextjs-agent-rules -->
# This is NOT the Next.js you know

This version has breaking changes — APIs, conventions, and file structure may all differ from your training data. Read the relevant guide in `node_modules/next/dist/docs/` before writing any code. Heed deprecation notices.
<!-- END:nextjs-agent-rules -->

## Mandatory Testing Policy
- Every new feature, server action, query, or bug fix MUST be accompanied by automated tests (`vitest` for unit/integration, `playwright` for critical E2E flows).
- No change is considered complete until `npx tsc --noEmit`, `npm test`, and `npm run build` all pass.
