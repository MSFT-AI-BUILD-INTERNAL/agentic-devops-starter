import { useState, type FormEvent } from 'react';
import { logger } from '../utils/logger';
import { askDecision, type DecisionAnswer } from '../services/decisionClient';

export function DecisionPanel() {
  const [prompt, setPrompt] = useState('');
  const [question, setQuestion] = useState('Should this request be approved?');
  const [answer, setAnswer] = useState<DecisionAnswer | null>(null);
  const [error, setError] = useState<string | null>(null);
  const [isLoading, setIsLoading] = useState(false);

  const handleSubmit = async (event: FormEvent) => {
    event.preventDefault();
    if (!prompt.trim() || !question.trim()) return;

    setIsLoading(true);
    setError(null);
    setAnswer(null);
    try {
      const result = await askDecision(prompt, question);
      setAnswer(result.answers[0] ?? null);
    } catch (requestError) {
      const message =
        requestError instanceof Error ? requestError.message : 'Decision request failed';
      logger.error('Decision request failed', requestError);
      setError(message);
    } finally {
      setIsLoading(false);
    }
  };

  const probability = answer?.probability ?? 0;
  const decision = answer?.kind === 'refused' ? 'Refused' : probability >= 0.5 ? 'Yes' : 'No';

  return (
    <div className="flex-1 overflow-y-auto p-6">
      <div className="mx-auto max-w-3xl space-y-6">
        <div>
          <h3 className="text-lg font-semibold text-text-primary">Microsoft Decision</h3>
          <p className="text-sm text-text-secondary mt-1">
            Enter shared context and a bounded yes/no question. The model returns a calibrated
            probability instead of generated prose.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="space-y-4">
          <label className="block text-sm font-medium text-text-primary">
            Prompt / context
            <textarea
              value={prompt}
              onChange={(event) => {
                setPrompt(event.target.value);
                setAnswer(null);
              }}
              disabled={isLoading}
              required
              rows={8}
              className="mt-2 w-full rounded-lg border border-border bg-secondary p-3 text-text-primary outline-none focus:border-accent"
              placeholder="Describe the request, incident, or change to evaluate..."
            />
          </label>

          <label className="block text-sm font-medium text-text-primary">
            Yes/no question
            <input
              value={question}
              onChange={(event) => {
                setQuestion(event.target.value);
                setAnswer(null);
              }}
              disabled={isLoading}
              required
              className="mt-2 w-full rounded-lg border border-border bg-secondary p-3 text-text-primary outline-none focus:border-accent"
            />
          </label>

          <button
            type="submit"
            disabled={isLoading || !prompt.trim() || !question.trim()}
            className="rounded-lg bg-accent px-5 py-2.5 font-medium text-white disabled:cursor-not-allowed disabled:opacity-50"
          >
            {isLoading ? 'Evaluating...' : 'Ask Microsoft Decision'}
          </button>
        </form>

        {error && <div className="rounded-lg bg-red-500/10 p-4 text-red-400">{error}</div>}

        {answer && (
          <div className="rounded-lg border border-border bg-secondary p-5">
            <div className="flex items-center justify-between">
              <span className="text-sm text-text-secondary">Decision</span>
              <span className="text-xs text-text-secondary">Model: microsoft-decision-1-1</span>
            </div>
            <div className="mt-3 text-3xl font-bold text-text-primary">{decision}</div>
            {answer.kind !== 'refused' && (
              <>
                <div className="mt-3 h-3 overflow-hidden rounded-full bg-primary">
                  <div
                    className="h-full bg-accent"
                    style={{ width: `${Math.round(probability * 100)}%` }}
                  />
                </div>
                <p className="mt-2 text-sm text-text-secondary">
                  Yes probability: {(probability * 100).toFixed(1)}%
                </p>
              </>
            )}
          </div>
        )}
      </div>
    </div>
  );
}
