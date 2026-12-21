# Public Pages — About

**Page:** `src/app/[locale]/(public)/about/page.tsx`
**Route:** `/[locale]/about`

## Components
**Directory:** `src/components/about/`

| Component | File | Description |
|-----------|------|-------------|
| AboutHero | `AboutHero.tsx` | Page hero section |
| MyStory | `MyStory.tsx` | Personal story/bio section |
| SkillsDeep | `SkillsDeep.tsx` | Detailed skills breakdown |
| ExperienceTimeline | `ExperienceTimeline.tsx` | Work experience timeline |
| StatsRow | `StatsRow.tsx` | Statistics row (receives dynamic `projectsCount` prop from `about/page.tsx`) |
| ValuesSection | `ValuesSection.tsx` | Core values/principles |
| AboutCTA | `AboutCTA.tsx` | Call-to-action at bottom |

## Data Sources
- `getPublishedProjectsCount()` from `src/lib/queries/projects.ts` — Cached published project count passed to `StatsRow`
- `src/data/skills.config.ts` — Skills configuration
- `src/data/skillsData.ts` — Skills data
- `src/data/timelineData.ts` — Timeline entries
