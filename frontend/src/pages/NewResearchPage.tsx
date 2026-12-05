import { useState } from 'react';
import { useNavigate } from 'react-router-dom';
import { Sparkles } from 'lucide-react';
import { apiRequest } from '../api/client';
import { Layout } from '../components/Layout';
import { ResearchProject } from './DashboardPage';

export function NewResearchPage() {
  const [title, setTitle] = useState('');
  const [topic, setTopic] = useState('');
  const [geography, setGeography] = useState('Global');
  const [period, setPeriod] = useState('2024-2026');
  const [questions, setQuestions] = useState('');
  const [depth, setDepth] = useState<'Basic' | 'Standard' | 'Detailed'>('Standard');
  const [error, setError] = useState('');
  const [submitting, setSubmitting] = useState(false);
  const navigate = useNavigate();

  const handleSubmit = async (e: React.FormEvent) => {
    e.preventDefault();
    setError('');
    setSubmitting(true);
    try {
      const project = await apiRequest<ResearchProject>('/research', {
        method: 'POST',
        body: JSON.stringify({
          title: title.trim() || null,
          research_topic: topic,
          geography,
          research_period: period,
          research_questions: questions.trim() || null,
          research_depth: depth,
        }),
      });
      navigate(`/research/${project.id}`);
    } catch (err: any) {
      setError(err.message || 'Failed to start research');
      setSubmitting(false);
    }
  };

  return (
    <Layout>
      <div className="mx-auto max-w-2xl">
        <div className="mb-6">
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Start New Market Research
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Configure your research scope. Our 7-agent pipeline will gather sources, verify claims, and draft a one-page brief.
          </p>
        </div>

        <form onSubmit={handleSubmit} className="rl-card space-y-6 p-6 sm:p-8">
          {error && (
            <div className="rounded-lg border border-red-200 bg-red-50 p-3.5 text-sm text-red-700">
              {error}
            </div>
          )}

          <div>
            <label className="block text-sm font-semibold text-slate-800">
              Research Topic or Industry <span className="text-red-500">*</span>
            </label>
            <input
              type="text"
              required
              minLength={3}
              placeholder="e.g., Indian Electric Vehicle Market"
              value={topic}
              onChange={(e) => setTopic(e.target.value)}
              className="rl-input"
            />
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-semibold text-slate-800">
                Geography / Region <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                required
                value={geography}
                onChange={(e) => setGeography(e.target.value)}
                className="rl-input"
              />
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-800">
                Research Period <span className="text-red-500">*</span>
              </label>
              <input
                type="text"
                required
                value={period}
                onChange={(e) => setPeriod(e.target.value)}
                className="rl-input"
              />
            </div>
          </div>

          <div className="grid gap-5 sm:grid-cols-2">
            <div>
              <label className="block text-sm font-semibold text-slate-800">Research Depth</label>
              <select
                value={depth}
                onChange={(e) => setDepth(e.target.value as any)}
                className="rl-input"
              >
                <option value="Basic">Basic (Fast, 3 queries)</option>
                <option value="Standard">Standard (Balanced, 5 queries)</option>
                <option value="Detailed">Detailed (Deep, 7 queries)</option>
              </select>
            </div>
            <div>
              <label className="block text-sm font-semibold text-slate-800">
                Custom Report Title <span className="text-xs font-normal text-slate-400">(Optional)</span>
              </label>
              <input
                type="text"
                placeholder="Auto-generated if left blank"
                value={title}
                onChange={(e) => setTitle(e.target.value)}
                className="rl-input"
              />
            </div>
          </div>

          <div>
            <label className="block text-sm font-semibold text-slate-800">
              Specific Research Questions <span className="text-xs font-normal text-slate-400">(Optional)</span>
            </label>
            <textarea
              rows={3}
              placeholder="e.g., What are the latest government subsidies and EV adoption rates?"
              value={questions}
              onChange={(e) => setQuestions(e.target.value)}
              className="rl-input"
            />
          </div>

          <div className="border-t border-slate-100 pt-4">
            <button type="submit" disabled={submitting} className="rl-btn-primary w-full py-3">
              <Sparkles className="h-4 w-4" />
              {submitting ? 'Launching Multi-Agent Workflow...' : 'Launch Research Workflow'}
            </button>
          </div>
        </form>
      </div>
    </Layout>
  );
}
