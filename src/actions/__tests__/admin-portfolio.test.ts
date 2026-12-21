import { describe, it, expect, vi, beforeEach } from 'vitest';

const revalidateTagMock = vi.fn();
const revalidatePathMock = vi.fn();

vi.mock('next/cache', () => ({
  revalidateTag: (...args: unknown[]) => revalidateTagMock(...args),
  revalidatePath: (...args: unknown[]) => revalidatePathMock(...args),
  unstable_cache: (fn: unknown) => fn,
}));

const dbChain = {
  set: vi.fn().mockReturnThis(),
  where: vi.fn().mockResolvedValue(undefined),
};

vi.mock('@/db', () => ({
  db: {
    update: vi.fn(() => dbChain),
    delete: vi.fn(() => ({ where: vi.fn().mockResolvedValue(undefined) })),
  },
  dbRetry: vi.fn((fn: () => unknown) => fn()),
}));

import {
  toggleProjectStatus,
  deleteProject,
  updateImageAlt,
  updateTechnology,
  deleteTechnology,
} from '@/actions/admin-portfolio';
import { PORTFOLIO_CACHE_TAG } from '@/lib/queries/projects';

describe('admin-portfolio cache invalidation', () => {
  beforeEach(() => {
    vi.clearAllMocks();
  });

  const assertFullInvalidation = () => {
    expect(revalidateTagMock).toHaveBeenCalledWith(PORTFOLIO_CACHE_TAG, 'max');
    expect(revalidatePathMock).toHaveBeenCalledWith('/[locale]', 'page');
    expect(revalidatePathMock).toHaveBeenCalledWith('/[locale]/about', 'page');
    expect(revalidatePathMock).toHaveBeenCalledWith('/[locale]/portfolio', 'page');
    expect(revalidatePathMock).toHaveBeenCalledWith('/[locale]/admin/portfolio', 'page');
  };

  it('invalidates cache on toggleProjectStatus', async () => {
    await toggleProjectStatus('proj-1', 'published');
    assertFullInvalidation();
  });

  it('invalidates cache on deleteProject', async () => {
    await deleteProject('proj-1');
    assertFullInvalidation();
  });

  it('invalidates cache on updateImageAlt', async () => {
    await updateImageAlt('img-1', 'new alt');
    assertFullInvalidation();
  });

  it('invalidates cache on updateTechnology', async () => {
    await updateTechnology('tech-1', 'Next.js', 'nextjs');
    assertFullInvalidation();
  });

  it('invalidates cache on deleteTechnology', async () => {
    await deleteTechnology('tech-1');
    assertFullInvalidation();
  });
});