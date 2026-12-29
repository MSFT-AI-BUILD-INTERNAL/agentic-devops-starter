import { getApiBaseUrl } from '../config/api';

export interface DecisionAnswer {
  kind: string;
  name: string;
  probability?: number;
  value?: string;
  level?: string;
}

export interface DecisionResponse {
  model: string;
  latencyMs: number;
  answers: DecisionAnswer[];
}

export async function askDecision(prompt: string, question: string): Promise<DecisionResponse> {
  const response = await fetch(`${getApiBaseUrl()}/v1/decisions`, {
    method: 'POST',
    credentials: 'include',
    headers: { 'Content-Type': 'application/json' },
    body: JSON.stringify({
      prompt: prompt.trim(),
      questions: [
        {
          name: 'decision',
          kind: 'boolean',
          instructions: question.trim(),
        },
      ],
    }),
  });
  if (!response.ok) {
    throw new Error(`Decision request failed (${response.status})`);
  }
  return (await response.json()) as DecisionResponse;
}
