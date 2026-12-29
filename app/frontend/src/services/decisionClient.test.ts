import { afterEach, describe, expect, it, vi } from 'vitest';
import { askDecision } from './decisionClient';

describe('askDecision', () => {
  afterEach(() => {
    vi.unstubAllGlobals();
  });

  it('sends prompt context as a boolean question', async () => {
    const fetchMock = vi.fn().mockResolvedValue({
      ok: true,
      json: async () => ({
        model: 'microsoft-decision-1-1',
        latencyMs: 10,
        answers: [{ kind: 'boolean', name: 'decision', probability: 0.8 }],
      }),
    });
    vi.stubGlobal('fetch', fetchMock);

    await askDecision('  Deploy today.  ', '  Is it safe?  ');

    const [url, options] = fetchMock.mock.calls[0];
    expect(url).toBe('/api/v1/decisions');
    expect(JSON.parse(options.body as string)).toEqual({
      prompt: 'Deploy today.',
      questions: [
        {
          name: 'decision',
          kind: 'boolean',
          instructions: 'Is it safe?',
        },
      ],
    });
    expect(options.credentials).toBe('include');
  });
});
