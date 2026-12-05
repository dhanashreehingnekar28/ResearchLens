import { useEffect, useState } from 'react';
import { useParams } from 'react-router-dom';
import {
  AlertTriangle,
  CheckCircle2,
  Download,
  ExternalLink,
  RefreshCw,
  X,
  XCircle,
} from 'lucide-react';
import { apiRequest, getExportPdfUrl } from '../api/client';
import { Layout } from '../components/Layout';
import { ResearchProject } from './DashboardPage';

interface Task {
  id: number;
  agent_name: string;
  execution_status: string;
  error_message?: string;
}

interface Source {
  id: number;
  source_title: string;
  publisher?: string;
  source_url: string;
  publication_date?: string;
  credibility_tier?: string;
  source_content_reference?: string;
}

interface Claim {
  id: number;
  claim_text: string;
  numerical_value?: string;
  unit?: string;
  currency?: string;
  geographic_scope?: string;
  reporting_period?: string;
  source_id?: number;
  supporting_excerpt?: string;
  verification_status: string;
  verification_notes?: string;
  source_title?: string;
  source_url?: string;
  publisher?: string;
  publication_date?: string;
}

interface Report {
  id: number;
  title: string;
  version: number;
  approval_status: string;
  report_content: {
    research_scope?: string;
    executive_summary?: string;
    market_overview?: string;
    key_statistics?: Array<{
      claim_id: number;
      source_id: number;
      label: string;
      value: string;
      period: string;
      verification_status: string;
    }>;
    trends?: string[];
    opportunities?: string[];
    challenges?: string[];
    outlook?: string;
    conclusion?: string;
    references?: Array<{
      source_id: number;
      title: string;
      publisher: string;
      url: string;
    }>;
  };
}

export function ResearchDetailPage() {
  const { id } = useParams();
  const projectId = Number(id);

  const [project, setProject] = useState<ResearchProject | null>(null);
  const [tasks, setTasks] = useState<Task[]>([]);
  const [metrics, setMetrics] = useState({
    sources_collected: 0,
    claims_extracted: 0,
    verified_claims: 0,
    flagged_claims: 0,
  });
  const [sources, setSources] = useState<Source[]>([]);
  const [claims, setClaims] = useState<Claim[]>([]);
  const [report, setReport] = useState<Report | null>(null);
  const [tab, setTab] = useState<'report' | 'claims' | 'sources'>('report');
  const [selectedClaim, setSelectedClaim] = useState<Claim | null>(null);
  const [editing, setEditing] = useState(false);
  const [editSummary, setEditSummary] = useState('');
  const [editOverview, setEditOverview] = useState('');
  const [editConclusion, setEditConclusion] = useState('');
  const [actionMsg, setActionMsg] = useState('');

  const fetchAll = async () => {
    try {
      const statusRes = await apiRequest<{
        project: ResearchProject;
        tasks: Task[];
        metrics: typeof metrics;
      }>(`/research/${projectId}/status`);
      setProject(statusRes.project);
      setTasks(statusRes.tasks);
      setMetrics(statusRes.metrics);

      if (['awaiting_approval', 'completed', 'failed'].includes(statusRes.project.status)) {
        const [srcs, clms] = await Promise.all([
          apiRequest<Source[]>(`/research/${projectId}/sources`),
          apiRequest<Claim[]>(`/research/${projectId}/claims`),
        ]);
        setSources(srcs);
        setClaims(clms);

        try {
          const rep = await apiRequest<Report>(`/research/${projectId}/report`);
          setReport(rep);
          setEditSummary(rep.report_content.executive_summary || '');
          setEditOverview(rep.report_content.market_overview || '');
          setEditConclusion(rep.report_content.conclusion || '');
        } catch {
          // report not yet generated
        }
      }
    } catch {
      // ignore
    }
  };

  useEffect(() => {
    fetchAll();
  }, [projectId]);

  useEffect(() => {
    if (!project) return;
    const active = !['awaiting_approval', 'completed', 'failed'].includes(project.status);
    if (!active) return;
    const timer = setInterval(fetchAll, 3000);
    return () => clearInterval(timer);
  }, [project?.status]);

  const handleRetry = async () => {
    await apiRequest(`/research/${projectId}/retry`, { method: 'POST' });
    fetchAll();
  };

  const handleSaveEdit = async () => {
    if (!report) return;
    const updated = {
      ...report.report_content,
      executive_summary: editSummary,
      market_overview: editOverview,
      conclusion: editConclusion,
    };
    const res = await apiRequest<Report>(`/reports/${report.id}`, {
      method: 'PUT',
      body: JSON.stringify({ report_content: updated, comments: 'Edited by researcher' }),
    });
    setReport(res);
    setEditing(false);
    setActionMsg('Report updated (new version saved).');
  };

  const handleApprove = async () => {
    if (!report) return;
    const res = await apiRequest<Report>(`/reports/${report.id}/approve`, {
      method: 'POST',
      body: JSON.stringify({ comments: 'Approved for export' }),
    });
    setReport(res);
    setActionMsg('Report approved! You can now export it as a PDF.');
    fetchAll();
  };

  const handleReject = async () => {
    if (!report) return;
    const res = await apiRequest<Report>(`/reports/${report.id}/reject`, {
      method: 'POST',
      body: JSON.stringify({ comments: 'Needs further review' }),
    });
    setReport(res);
    setActionMsg('Report rejected.');
  };

  const openEvidenceByClaimId = (claimId: number) => {
    const found = claims.find((c) => c.id === claimId);
    if (found) setSelectedClaim(found);
  };

  if (!project) {
    return (
      <Layout>
        <p className="text-sm text-slate-500">Loading research project...</p>
      </Layout>
    );
  }

  return (
    <Layout>
      <div className="flex flex-wrap items-start justify-between gap-4">
        <div>
          <h1 className="text-2xl font-bold text-slate-900">{project.title || project.research_topic}</h1>
          <p className="text-sm text-slate-500">
            {project.geography} • {project.research_period} • Depth: {project.research_depth}
          </p>
        </div>
        <div className="flex items-center gap-2">
          <span className="rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold capitalize text-blue-700">
            {project.current_stage || project.status}
          </span>
          {project.status === 'failed' && (
            <button
              onClick={handleRetry}
              className="inline-flex items-center gap-1.5 rounded-lg bg-amber-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-amber-700"
            >
              <RefreshCw className="h-3.5 w-3.5" /> Retry Workflow
            </button>
          )}
        </div>
      </div>

      {project.error_message && (
        <div className="mt-4 rounded-xl border border-red-200 bg-red-50 p-4 text-sm text-red-800">
          <strong>Workflow Error:</strong> {project.error_message}
        </div>
      )}

      {/* Progress & Metrics Bar */}
      <div className="mt-6 grid gap-4 sm:grid-cols-4">
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <span className="text-xs text-slate-500">Sources Collected</span>
          <p className="mt-1 text-2xl font-bold text-slate-900">{metrics.sources_collected}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <span className="text-xs text-slate-500">Claims Extracted</span>
          <p className="mt-1 text-2xl font-bold text-slate-900">{metrics.claims_extracted}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <span className="text-xs text-slate-500">Verified Claims</span>
          <p className="mt-1 text-2xl font-bold text-emerald-600">{metrics.verified_claims}</p>
        </div>
        <div className="rounded-xl border border-slate-200 bg-white p-4">
          <span className="text-xs text-slate-500">Flagged / Unverified</span>
          <p className="mt-1 text-2xl font-bold text-amber-600">{metrics.flagged_claims}</p>
        </div>
      </div>

      {/* Agent Stage Tracker */}
      <div className="mt-6 rounded-xl border border-slate-200 bg-white p-4">
        <h3 className="text-xs font-semibold uppercase tracking-wider text-slate-500">Multi-Agent Execution Stages</h3>
        <div className="mt-3 flex flex-wrap gap-2">
          {tasks.map((t) => (
            <span
              key={t.id}
              className={`inline-flex items-center gap-1.5 rounded-lg px-3 py-1.5 text-xs font-medium ${
                t.execution_status === 'completed'
                  ? 'bg-emerald-50 text-emerald-700'
                  : t.execution_status === 'failed'
                  ? 'bg-red-50 text-red-700'
                  : 'bg-blue-50 text-blue-700'
              }`}
            >
              {t.agent_name}: {t.execution_status}
            </span>
          ))}
        </div>
      </div>

      {/* Tabs */}
      <div className="mt-6 flex gap-2 border-b border-slate-200">
        {(['report', 'claims', 'sources'] as const).map((t) => (
          <button
            key={t}
            onClick={() => setTab(t)}
            className={`px-4 py-2 text-sm font-semibold capitalize border-b-2 ${
              tab === t ? 'border-blue-600 text-blue-600' : 'border-transparent text-slate-500 hover:text-slate-800'
            }`}
          >
            {t === 'report' ? 'Research Brief & Review' : t === 'claims' ? `Claims (${claims.length})` : `Sources (${sources.length})`}
          </button>
        ))}
      </div>

      {actionMsg && (
        <div className="mt-4 rounded-lg bg-emerald-50 p-3 text-sm text-emerald-800">{actionMsg}</div>
      )}

      {tab === 'report' && (
        <div className="mt-6">
          {!report ? (
            <div className="rounded-xl border border-slate-200 bg-white p-8 text-center text-sm text-slate-500">
              {project.status === 'failed'
                ? 'Report generation did not complete due to an error.'
                : 'Agents are currently working on your research brief. This page updates automatically...'}
            </div>
          ) : (
            <div className="space-y-6 rounded-xl border border-slate-200 bg-white p-6 shadow-sm">
              <div className="flex flex-wrap items-center justify-between gap-4 border-b border-slate-100 pb-4">
                <div>
                  <h2 className="text-xl font-bold text-slate-900">{report.title}</h2>
                  <p className="text-xs text-slate-500">
                    Version {report.version} • Status:{' '}
                    <span className="font-semibold uppercase">{report.approval_status.replace('_', ' ')}</span>
                  </p>
                </div>
                <div className="flex flex-wrap gap-2">
                  <button
                    onClick={() => setEditing(!editing)}
                    className="rounded-lg border border-slate-300 px-3 py-1.5 text-xs font-semibold text-slate-700 hover:bg-slate-50"
                  >
                    {editing ? 'Cancel Edit' : 'Edit Report'}
                  </button>
                  <button
                    onClick={handleApprove}
                    className="inline-flex items-center gap-1 rounded-lg bg-emerald-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-emerald-700"
                  >
                    <CheckCircle2 className="h-3.5 w-3.5" /> Approve
                  </button>
                  <button
                    onClick={handleReject}
                    className="inline-flex items-center gap-1 rounded-lg bg-red-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-red-700"
                  >
                    <XCircle className="h-3.5 w-3.5" /> Reject
                  </button>
                  {report.approval_status === 'approved' && (
                    <a
                      href={getExportPdfUrl(report.id)}
                      target="_blank"
                      rel="noreferrer"
                      className="inline-flex items-center gap-1 rounded-lg bg-blue-600 px-3 py-1.5 text-xs font-semibold text-white hover:bg-blue-700"
                    >
                      <Download className="h-3.5 w-3.5" /> Export PDF
                    </a>
                  )}
                </div>
              </div>

              {editing ? (
                <div className="space-y-4">
                  <div>
                    <label className="block text-xs font-semibold uppercase text-slate-500">Executive Summary</label>
                    <textarea rows={3} value={editSummary} onChange={(e) => setEditSummary(e.target.value)} className="mt-1 w-full rounded-lg border p-2 text-sm" />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold uppercase text-slate-500">Market Overview</label>
                    <textarea rows={4} value={editOverview} onChange={(e) => setEditOverview(e.target.value)} className="mt-1 w-full rounded-lg border p-2 text-sm" />
                  </div>
                  <div>
                    <label className="block text-xs font-semibold uppercase text-slate-500">Conclusion</label>
                    <textarea rows={3} value={editConclusion} onChange={(e) => setEditConclusion(e.target.value)} className="mt-1 w-full rounded-lg border p-2 text-sm" />
                  </div>
                  <button onClick={handleSaveEdit} className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-semibold text-white">
                    Save New Version
                  </button>
                </div>
              ) : (
                <div className="space-y-5 text-sm text-slate-700">
                  <section>
                    <h3 className="font-semibold text-slate-900">Executive Summary</h3>
                    <p className="mt-1 leading-relaxed">{report.report_content.executive_summary}</p>
                  </section>

                  <section>
                    <h3 className="font-semibold text-slate-900">Market Overview</h3>
                    <p className="mt-1 leading-relaxed">{report.report_content.market_overview}</p>
                  </section>

                  {report.report_content.key_statistics && report.report_content.key_statistics.length > 0 && (
                    <section>
                      <h3 className="font-semibold text-slate-900">Key Market Statistics (Click to Inspect Evidence)</h3>
                      <div className="mt-2 grid gap-2 sm:grid-cols-2">
                        {report.report_content.key_statistics.map((st, idx) => (
                          <button
                            key={idx}
                            onClick={() => openEvidenceByClaimId(st.claim_id)}
                            className="rounded-lg border border-slate-200 p-3 text-left hover:border-blue-400 hover:bg-blue-50/40"
                          >
                            <div className="flex items-center justify-between">
                              <span className="font-bold text-blue-700">{st.value || 'Metric'}</span>
                              <span className="text-[11px] font-medium text-slate-500">[S{st.source_id}] • {st.verification_status}</span>
                            </div>
                            <p className="mt-1 text-xs text-slate-600">{st.label}</p>
                          </button>
                        ))}
                      </div>
                    </section>
                  )}

                  <div className="grid gap-4 md:grid-cols-3">
                    <ListSection title="Major Trends" items={report.report_content.trends} />
                    <ListSection title="Opportunities" items={report.report_content.opportunities} />
                    <ListSection title="Challenges & Risks" items={report.report_content.challenges} />
                  </div>

                  {report.report_content.outlook && (
                    <section className="rounded-lg bg-slate-50 p-3">
                      <h3 className="text-xs font-semibold uppercase text-slate-500">Future Outlook (AI-Generated Projection)</h3>
                      <p className="mt-1 text-sm">{report.report_content.outlook}</p>
                    </section>
                  )}

                  <section>
                    <h3 className="font-semibold text-slate-900">Conclusion</h3>
                    <p className="mt-1 leading-relaxed">{report.report_content.conclusion}</p>
                  </section>

                  {report.report_content.references && (
                    <section className="border-t border-slate-100 pt-4">
                      <h3 className="font-semibold text-slate-900">References</h3>
                      <ul className="mt-2 space-y-1 text-xs">
                        {report.report_content.references.map((ref) => (
                          <li key={ref.source_id}>
                            <span className="font-semibold">[S{ref.source_id}]</span> {ref.title} ({ref.publisher}) —{' '}
                            <a href={ref.url} target="_blank" rel="noreferrer" className="text-blue-600 hover:underline">
                              {ref.url}
                            </a>
                          </li>
                        ))}
                      </ul>
                    </section>
                  )}
                </div>
              )}
            </div>
          )}
        </div>
      )}

      {tab === 'claims' && (
        <div className="mt-6 space-y-3">
          {claims.map((c) => (
            <div
              key={c.id}
              onClick={() => setSelectedClaim(c)}
              className="cursor-pointer rounded-xl border border-slate-200 bg-white p-4 hover:border-blue-400"
            >
              <div className="flex items-center justify-between gap-2">
                <span className="font-semibold text-slate-900">
                  {c.currency} {c.numerical_value} {c.unit}
                </span>
                <StatusBadge status={c.verification_status} />
              </div>
              <p className="mt-1 text-sm text-slate-700">{c.claim_text}</p>
              <p className="mt-1 text-xs text-slate-500">
                Source: {c.source_title || 'N/A'} • Period: {c.reporting_period}
              </p>
            </div>
          ))}
        </div>
      )}

      {tab === 'sources' && (
        <div className="mt-6 space-y-3">
          {sources.map((s) => (
            <div key={s.id} className="rounded-xl border border-slate-200 bg-white p-4">
              <div className="flex items-start justify-between gap-4">
                <div>
                  <span className="text-xs font-semibold text-blue-600">[S{s.id}] {s.credibility_tier}</span>
                  <h4 className="font-semibold text-slate-900">{s.source_title}</h4>
                  <p className="text-xs text-slate-500">{s.publisher} {s.publication_date ? `• ${s.publication_date}` : ''}</p>
                </div>
                <a
                  href={s.source_url}
                  target="_blank"
                  rel="noreferrer"
                  className="inline-flex items-center gap-1 text-xs font-medium text-blue-600 hover:underline"
                >
                  Open <ExternalLink className="h-3.5 w-3.5" />
                </a>
              </div>
            </div>
          ))}
        </div>
      )}

      {/* Evidence Inspection Modal */}
      {selectedClaim && (
        <div className="fixed inset-0 z-50 flex items-center justify-center bg-black/40 p-4">
          <div className="w-full max-w-lg rounded-2xl bg-white p-6 shadow-xl">
            <div className="flex items-center justify-between border-b border-slate-100 pb-3">
              <h3 className="font-bold text-slate-900">Evidence Inspection</h3>
              <button onClick={() => setSelectedClaim(null)} className="text-slate-400 hover:text-slate-600">
                <X className="h-5 w-5" />
              </button>
            </div>
            <div className="mt-4 space-y-3 text-sm">
              <div>
                <span className="text-xs font-semibold uppercase text-slate-400">Claim</span>
                <p className="text-slate-900">{selectedClaim.claim_text}</p>
              </div>
              <div className="flex gap-4">
                <div>
                  <span className="text-xs font-semibold uppercase text-slate-400">Value</span>
                  <p className="font-semibold text-blue-700">
                    {selectedClaim.currency} {selectedClaim.numerical_value || 'N/A'} {selectedClaim.unit}
                  </p>
                </div>
                <div>
                  <span className="text-xs font-semibold uppercase text-slate-400">Status</span>
                  <div className="mt-0.5"><StatusBadge status={selectedClaim.verification_status} /></div>
                </div>
              </div>
              <div>
                <span className="text-xs font-semibold uppercase text-slate-400">Supporting Excerpt</span>
                <blockquote className="mt-1 rounded-lg bg-slate-50 p-3 text-xs italic text-slate-700">
                  "{selectedClaim.supporting_excerpt || 'No excerpt available'}"
                </blockquote>
              </div>
              <div>
                <span className="text-xs font-semibold uppercase text-slate-400">Verification Notes</span>
                <p className="text-xs text-slate-600">{selectedClaim.verification_notes}</p>
              </div>
              {selectedClaim.source_url && (
                <div className="pt-2">
                  <a
                    href={selectedClaim.source_url}
                    target="_blank"
                    rel="noreferrer"
                    className="inline-flex items-center gap-1.5 text-xs font-semibold text-blue-600 hover:underline"
                  >
                    Open Original Source ({selectedClaim.publisher}) <ExternalLink className="h-3.5 w-3.5" />
                  </a>
                </div>
              )}
            </div>
          </div>
        </div>
      )}
    </Layout>
  );
}

function ListSection({ title, items }: { title: string; items?: string[] }) {
  if (!items || items.length === 0) return null;
  return (
    <div className="rounded-lg border border-slate-100 p-3">
      <h4 className="font-semibold text-slate-900">{title}</h4>
      <ul className="mt-2 list-disc space-y-1 pl-4 text-xs text-slate-600">
        {items.map((item, i) => (
          <li key={i}>{item}</li>
        ))}
      </ul>
    </div>
  );
}

function StatusBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    Verified: 'bg-emerald-50 text-emerald-700',
    'Needs Review': 'bg-amber-50 text-amber-700',
    Conflicting: 'bg-orange-50 text-orange-700',
    Unverified: 'bg-red-50 text-red-700',
  };
  return (
    <span className={`inline-flex items-center gap-1 rounded-full px-2.5 py-0.5 text-xs font-semibold ${styles[status] || 'bg-slate-100 text-slate-700'}`}>
      {status === 'Conflicting' && <AlertTriangle className="h-3 w-3" />}
      {status}
    </span>
  );
}
