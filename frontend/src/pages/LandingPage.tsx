import { Link } from 'react-router-dom';
import { CheckCircle2, FileSearch, FileText, ShieldCheck, Sparkles } from 'lucide-react';

export function LandingPage() {
  return (
    <div className="min-h-screen bg-gradient-to-b from-slate-50 to-white">
      <header className="mx-auto flex max-w-6xl items-center justify-between px-6 py-5">
        <div className="flex items-center gap-2">
          <FileText className="h-7 w-7 text-blue-600" />
          <span className="text-xl font-bold text-slate-900">ResearchLens</span>
        </div>
        <div className="flex items-center gap-3">
          <Link to="/login" className="rounded-lg px-4 py-2 text-sm font-medium text-slate-700 hover:bg-slate-100">
            Log in
          </Link>
          <Link to="/register" className="rounded-lg bg-blue-600 px-4 py-2 text-sm font-medium text-white hover:bg-blue-700">
            Get Started
          </Link>
        </div>
      </header>

      <main className="mx-auto max-w-6xl px-6 py-16">
        <div className="mx-auto max-w-3xl text-center">
          <span className="inline-flex items-center gap-1.5 rounded-full bg-blue-50 px-3 py-1 text-xs font-semibold text-blue-700">
            <Sparkles className="h-3.5 w-3.5" /> Multi-Agent Market Research & Verification
          </span>
          <h1 className="mt-5 text-4xl font-extrabold tracking-tight text-slate-900 sm:text-5xl">
            Verified One-Page Market Research Briefs in Minutes
          </h1>
          <p className="mt-5 text-lg text-slate-600">
            Powered by a 7-stage multi-agent AI workflow, real-time web search, deterministic claim verification,
            human-in-the-loop review, and executive PDF export.
          </p>
          <div className="mt-8 flex justify-center gap-4">
            <Link to="/register" className="rounded-xl bg-blue-600 px-6 py-3 text-sm font-semibold text-white shadow-sm hover:bg-blue-700">
              Start Researching Free
            </Link>
            <Link to="/login" className="rounded-xl border border-slate-300 bg-white px-6 py-3 text-sm font-semibold text-slate-700 hover:bg-slate-50">
              Sign In
            </Link>
          </div>
        </div>

        <div className="mt-20 grid gap-6 md:grid-cols-3">
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <FileSearch className="h-8 w-8 text-blue-600" />
            <h3 className="mt-4 text-lg font-semibold text-slate-900">Real Web Research</h3>
            <p className="mt-2 text-sm text-slate-600">
              Retrieves live data from credible industry, government, and financial sources via Tavily Search API.
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <CheckCircle2 className="h-8 w-8 text-emerald-600" />
            <h3 className="mt-4 text-lg font-semibold text-slate-900">Deterministic Verification</h3>
            <p className="mt-2 text-sm text-slate-600">
              Cross-checks every extracted statistic against original source excerpts and flags conflicts automatically.
            </p>
          </div>
          <div className="rounded-2xl border border-slate-200 bg-white p-6 shadow-sm">
            <ShieldCheck className="h-8 w-8 text-indigo-600" />
            <h3 className="mt-4 text-lg font-semibold text-slate-900">Human Review & PDF Export</h3>
            <p className="mt-2 text-sm text-slate-600">
              Inspect citations, edit drafts, approve reports, and export publication-ready one-page PDFs.
            </p>
          </div>
        </div>
      </main>
    </div>
  );
}
