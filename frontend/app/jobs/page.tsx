"use client"

import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { JobList } from "@/components/JobList"
import { DottedSeparator } from "@/components/DottedSeparator"
import { Search, Filter, Plus, RefreshCw } from "lucide-react"

export default function JobsPage() {
  const [jobs, setJobs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [syncResult, setSyncResult] = useState<{ added: number; skipped: number; failed: number } | null>(null)
  const [view, setView] = useState<"matched" | "all">("matched")

  const loadJobs = async () => {
    const load = view === "matched" ? api.getMatchedJobs() : api.getJobs()
    const data = await load
    setJobs(data)
    setLoading(false)
  }

  useEffect(() => {
    loadJobs()
  }, [view])

  const handleSync = async () => {
    setSyncing(true)
    setSyncResult(null)
    try {
      const res: any = await api.ingest()
      setSyncResult({
        added: res.added ?? 0,
        skipped: res.skipped ?? 0,
        failed: res.failed ?? 0,
      })
      await loadJobs()
    } catch (err) {
      console.error("Sync failed", err)
    } finally {
      setSyncing(false)
    }
  }

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center py-24">
        <div className="text-white/50">Loading jobs…</div>
      </div>
    )
  }

  return (
    <div className="min-h-screen px-6 py-8 max-w-5xl mx-auto space-y-6">
      <div className="flex flex-col md:flex-row md:items-center justify-between gap-4 border-b border-dotted border-white/10 pb-6">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Job Feed</h1>
          <p className="text-sm text-white/50 mt-1">
            Ranked by match score against your profile. Open the original posting to apply.
          </p>
        </div>
        <div className="flex items-center gap-3">
          <button
            onClick={() => setView("all")}
            className={`text-xs font-medium px-3 py-1.5 rounded-lg border transition-colors ${
              view === "all"
                ? "bg-nothing-orange text-black border-nothing-orange"
                : "border-white/10 text-white/60 hover:bg-white/5"
            }`}
          >
            All jobs
          </button>
          <button
            onClick={() => setView("matched")}
            className={`text-xs font-medium px-3 py-1.5 rounded-lg border transition-colors ${
              view === "matched"
                ? "bg-nothing-orange text-black border-nothing-orange"
                : "border-white/10 text-white/60 hover:bg-white/5"
            }`}
          >
            Matched only
          </button>
          <button
            onClick={handleSync}
            disabled={syncing}
            className={`flex items-center gap-2 bg-nothing-orange text-black font-medium px-4 py-2 rounded-lg hover:bg-orange-400 transition-colors disabled:opacity-50 disabled:cursor-not-allowed`}
          >
            {syncing && <RefreshCw size={16} className="animate-spin" />}
            <Plus size={16} />
            {syncing ? "Syncing…" : syncResult ? `Synced (+${syncResult.added}, –${syncResult.skipped})` : "Sync now"}
          </button>
        </div>
      </div>

      {syncResult && (
        <div className="text-xs text-white/60 mb-4">
          Added {syncResult.added} • Skipped {syncResult.skipped} duplicates
          {syncResult.failed > 0 && ` • ${syncResult.failed} source(s) failed`}
        </div>
      )}

      <div className="flex items-center gap-2 text-xs text-white/40 mb-4">
        <Search size={14} />
        <span>Filtering {jobs.length} jobs</span>
        <span className="border-l border-white/10 px-4"></span>
        <Filter size={14} />
        <span>Sort: Match score ▾</span>
      </div>

      <DottedSeparator />

      <JobList jobs={jobs} emptyMessage="No jobs found. Sync jobs or save your profile first." />

      <div className="mt-8 text-center text-white/30 text-xs">
        CareerPilot • Jobs refresh on sync. Application tracking comes next.
      </div>
    </div>
  )
}
