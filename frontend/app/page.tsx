"use client"

import { useEffect, useState } from "react"
import Link from "next/link"
import { api } from "@/lib/api"
import { DottedSeparator } from "@/components/DottedSeparator"
import { ProfileEditor } from "@/components/ProfileEditor"
import {
  Rocket,
  Mail,
  Calendar,
  Zap,
  TrendingUp,
  RefreshCw,
  Briefcase,
} from "lucide-react"

interface Job {
  id: number
  title: string
  company: string
  location?: string | null
  remote?: boolean
  match_score?: number | null
  source?: string
  posted_at?: string | null
  status?: string | null
}

export default function Dashboard() {
  const [profile, setProfile] = useState<any>(null)
  const [jobs, setJobs] = useState<Job[]>([])
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [syncResult, setSyncResult] = useState<{ added: number; skipped: number; failed: number; cached: number } | null>(null)
  const [applicationsCount, setApplicationsCount] = useState<number>(0)

  const loadJobs = async () => {
    const [p, j] = await Promise.all([api.getProfile(), api.getMatchedJobs()])
    setProfile(p)
    setJobs(j)
  }

  const loadApplicationsCount = async () => {
    try {
      const res: any = await api.getApplicationsCount()
      setApplicationsCount(res.count ?? 0)
    } catch (e) {
      console.error("Failed to load applications count", e)
    }
  }

  useEffect(() => {
    loadJobs().finally(() => setLoading(false))
    loadApplicationsCount()
  }, [])

  const handleSync = async () => {
    setSyncing(true)
    setSyncResult(null)
    try {
      const res: any = await api.ingest()
      setSyncResult({
        added: res.added ?? 0,
        skipped: res.skipped ?? 0,
        failed: res.failed ?? 0,
        cached: res.cached ?? 0,
      })
      await loadJobs()
    } catch (err) {
      console.error("Sync failed", err)
    } finally {
      setSyncing(false)
    }
  }

  const matched = jobs.filter((j) => (j.match_score ?? 0) >= 60)
  const repliesPending = 0

  if (loading) {
    return (
      <div className="min-h-screen flex flex-col items-center justify-center py-24">
        <div className="text-white/50">Preparing today&apos;s mission…</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen px-6 py-8 max-w-5xl mx-auto space-y-8">
      {/* Header */}
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-dotted border-white/10 pb-6">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">CareerPilot</h1>
          <p className="text-sm text-white/50 mt-1">
            Your AI job-hunt autopilot — match, tailor, apply, review.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <Link href="/jobs" className="text-xs font-medium text-white border border-white/10 px-3 py-1.5 rounded-lg hover:bg-white/5 transition-colors">
            Open jobs
          </Link>
          <button
            onClick={handleSync}
            disabled={syncing}
            className={`bg-nothing-orange text-black font-medium px-4 py-2 rounded-lg hover:bg-orange-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed flex items-center gap-2`}
          >
            {syncing && <RefreshCw size={16} className="animate-spin" />}
            {syncing
              ? "Syncing…"
              : syncResult
                ? `Synced (+${syncResult.added}, –${syncResult.skipped}${syncResult.cached > 0 ? `, ${syncResult.cached} cached` : ""}${syncResult.failed > 0 ? `, ${syncResult.failed} failed` : ""})`
                : "Sync jobs"}
          </button>
        </div>
      </div>

      {/* Today&apos;s mission */}
      <section className="grid grid-cols-1 md:grid-cols-4 gap-4">
        <StatCard
          icon={<Rocket className="text-nothing-orange" />}
          label="Matched today"
          value={matched.length}
          sub="Strong fit for your profile"
        />
        <StatCard
          icon={<Mail className="text-white/60" />}
          label="Applications"
          value={applicationsCount}
          sub="Applied in last 7 days"
        />
        <StatCard
          icon={<Calendar className="text-white/60" />}
          label="Follow-ups due"
          value={repliesPending}
          sub="Awaiting your reply"
        />
        <StatCard
          icon={<TrendingUp className="text-white/60" />}
          label="Response rate"
          value="—%"
          sub="Tracked automatically"
        />
      </section>

      <DottedSeparator />

      {/* Quick actions / profile */}
      <section className="grid grid-cols-1 lg:grid-cols-3 gap-6">
        <div className="lg:col-span-2">
          <ProfileEditor onSave={loadJobs} />
        </div>
        <div className="space-y-4">
          <div className="card p-5">
            <h3 className="text-sm font-medium text-white mb-4 uppercase tracking-wider text-white/70">
              Next steps
            </h3>
            <div className="space-y-3">
              <ActionRow
                icon={<Zap className="text-nothing-orange w-4 h-4 shrink-0" />}
                label="Review matched jobs and approve applications"
              />
              <ActionRow
                icon={<Mail className="text-white/40 w-4 h-4 shrink-0" />}
                label="Send follow-ups to yesterday&apos;s applications"
              />
              <ActionRow
                icon={<Calendar className="text-white/40 w-4 h-4 shrink-0" />}
                label="Block tomorrow&apos;s apply time in your planner"
              />
              <Link
                href="/tracker"
                className="flex items-center gap-3 text-sm text-white/80 hover:text-white transition-colors"
              >
                <Briefcase className="w-4 h-4 shrink-0" />
                <span>View application tracker</span>
              </Link>
            </div>
          </div>
        </div>
      </section>

      <DottedSeparator />

      {/* Matched jobs preview */}
      <section>
        <div className="flex items-center justify-between mb-4">
          <h2 className="text-lg font-semibold text-white">Top matches</h2>
          <a
            href="/jobs"
            className="text-xs font-medium text-nothing-orange hover:underline"
          >
            View all {jobs.length} jobs
          </a>
        </div>
        <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
          {matched.slice(0, 4).map((job) => (
            <article key={job.id} className="card p-4 border-dotted-b border-white/5">
              <div className="flex items-start justify-between mb-2">
                <h3 className="text-base font-medium text-white">{job.title}</h3>
                <span className="text-xs font-medium bg-nothing-orange/10 text-nothing-orange px-2 py-0.5 rounded">
                  {job.match_score}% match
                </span>
              </div>
              <p className="text-sm text-white/60 mb-2">{job.company}</p>
              <div className="flex items-center gap-1 text-xs text-white/40">
                <span>{job.remote ? "Remote" : job.location}</span>
                <span>•</span>
                <span>{new Date(job.posted_at ?? Date.now()).toLocaleDateString()}</span>
              </div>
            </article>
          ))}
        </div>
        {matched.length === 0 && (
          <div className="text-sm text-white/50 mt-4">
            No strong matches yet — save your profile and sync jobs.
          </div>
        )}
      </section>
    </div>
  )
}

function StatCard({ icon, label, value, sub }: { icon: React.ReactNode; label: string; value: React.ReactNode; sub: string }) {
  return (
    <div className="card p-5">
      <div className="flex items-center gap-3 mb-3">{icon}</div>
      <div className="text-2xl font-bold text-white">{value}</div>
      <p className="text-sm text-white/60">{label}</p>
      <p className="text-xs text-white/40 mt-1">{sub}</p>
    </div>
  )
}

function ActionRow({ icon, label }: { icon: React.ReactNode; label: string }) {
  return (
    <div className="flex items-center gap-3 text-sm text-white/80">
      {icon}
      <span>{label}</span>
    </div>
  )
}
