import { useEffect, useState } from 'react';
import { Link } from 'react-router-dom';
import {
  AlertCircle,
  ArrowRight,
  CheckCircle2,
  Clock,
  FolderKanban,
  PlusCircle,
} from 'lucide-react';
import { apiRequest } from '../api/client';
import { Layout } from '../components/Layout';
import { useAuth } from '../context/AuthContext';

export interface ResearchProject {
  id: number;
  title: string;
  research_topic: string;
  geography: string;
  research_period: string;
  research_depth: string;
  status: string;
  current_stage: string;
  error_message?: string;
  created_at: string;
  sources_count: number;
  claims_count: number;
  verified_claims_count: number;
  has_report: boolean;
}

export function DashboardPage() {
  const { user } = useAuth();
  const [projects, setProjects] = useState<ResearchProject[]>([]);
  const [loading, setLoading] = useState(true);

  useEffect(() => {
    apiRequest<ResearchProject[]>('/research')
      .then(setProjects)
      .catch(() => {})
      .finally(() => setLoading(false));
  }, []);

  const total = projects.length;
  const completed = projects.filter((p) => p.status === 'completed').length;
  const awaiting = projects.filter((p) => p.status === 'awaiting_approval').length;
  const failed = projects.filter((p) => p.status === 'failed').length;

  return (
    <Layout>
      {/* Header */}
      <div className="flex flex-wrap items-center justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold tracking-tight text-slate-900">
            Welcome back, {user?.name}
          </h1>
          <p className="mt-1 text-sm text-slate-500">
            Monitor your multi-agent market research projects, verified claims, and executive briefs.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/research" className="rl-btn-secondary">
            View History
          </Link>
          <Link to="/research/new" className="rl-btn-primary">
            <PlusCircle className="h-4 w-4" /> New Research
          </Link>
        </div>
      </div>

      {/* Stat Cards */}
      <div className="mt-7 grid gap-4 sm:grid-cols-2 lg:grid-cols-4">
        <StatCard
          label="Total Projects"
          value={total}
          icon={FolderKanban}
          accent="bg-blue-50 text-blue-600"
        />
        <StatCard
          label="Completed Briefs"
          value={completed}
          icon={CheckCircle2}
          accent="bg-emerald-50 text-emerald-600"
        />
        <StatCard
          label="Awaiting Review"
          value={awaiting}
          icon={Clock}
          accent="bg-amber-50 text-amber-600"
        />
        <StatCard
          label="Failed Operations"
          value={failed}
          icon={AlertCircle}
          accent="bg-red-50 text-red-600"
        />
      </div>

      {/* Recent Research Activity */}
      <div className="rl-card mt-8 overflow-hidden">
        <div className="flex items-center justify-between border-b border-slate-100 px-6 py-4">
          <h2 className="text-base font-semibold text-slate-900">Recent Research Activity</h2>
          {projects.length > 0 && (
            <Link
              to="/research"
              className="inline-flex items-center gap-1 text-xs font-semibold text-blue-600 hover:text-blue-700"
            >
              All projects <ArrowRight className="h-3.5 w-3.5" />
            </Link>
          )}
        </div>

        {loading ? (
          <div className="space-y-3 p-6">
            {[1, 2, 3].map((i) => (
              <div key={i} className="h-14 animate-pulse rounded-lg bg-slate-100" />
            ))}
          </div>
        ) : projects.length === 0 ? (
          <div className="px-6 py-12 text-center">
            <div className="mx-auto flex h-12 w-12 items-center justify-center rounded-full bg-blue-50 text-blue-600">
              <FolderKanban className="h-6 w-6" />
            </div>
            <h3 className="mt-3 text-sm font-semibold text-slate-900">No research projects yet</h3>
            <p className="mt-1 text-xs text-slate-500">
              Launch your first multi-agent research workflow to generate a verified one-page brief.
            </p>
            <Link to="/research/new" className="rl-btn-primary mt-4">
              <PlusCircle className="h-4 w-4" /> Start New Research
            </Link>
          </div>
        ) : (
          <div className="divide-y divide-slate-100">
            {projects.slice(0, 6).map((p) => (
              <Link
                key={p.id}
                to={`/research/${p.id}`}
                className="flex flex-wrap items-center justify-between gap-4 px-6 py-4 transition-colors hover:bg-slate-50/80"
              >
                <div className="min-w-0 flex-1">
                  <p className="truncate text-sm font-semibold text-slate-900">
                    {p.title || p.research_topic}
                  </p>
                  <p className="mt-0.5 text-xs text-slate-500">
                    {p.geography} • {p.research_period} • {p.sources_count} sources •{' '}
                    {p.verified_claims_count} verified claims
                  </p>
                </div>
                <ProjectStatusPill status={p.status} />
              </Link>
            ))}
          </div>
        )}
      </div>
    </Layout>
  );
}

function StatCard({
  label,
  value,
  icon: Icon,
  accent,
}: {
  label: string;
  value: number;
  icon: any;
  accent: string;
}) {
  return (
    <div className="rl-card-hover p-5">
      <div className="flex items-center justify-between">
        <span className="text-xs font-semibold uppercase tracking-wider text-slate-500">{label}</span>
        <div className={`flex h-9 w-9 items-center justify-center rounded-lg ${accent}`}>
          <Icon className="h-4 w-4" />
        </div>
      </div>
      <p className="mt-3 text-3xl font-bold tracking-tight text-slate-900">{value}</p>
    </div>
  );
}

export function ProjectStatusPill({ status }: { status: string }) {
  const styles: Record<string, string> = {
    completed: 'bg-emerald-50 text-emerald-700 ring-emerald-600/20',
    awaiting_approval: 'bg-amber-50 text-amber-700 ring-amber-600/20',
    failed: 'bg-red-50 text-red-700 ring-red-600/20',
  };
  return (
    <span
      className={`inline-flex items-center rounded-full px-2.5 py-1 text-xs font-semibold capitalize ring-1 ring-inset ${
        styles[status] || 'bg-blue-50 text-blue-700 ring-blue-600/20'
      }`}
    >
      {status.replace('_', ' ')}
    </span>
  );
}
