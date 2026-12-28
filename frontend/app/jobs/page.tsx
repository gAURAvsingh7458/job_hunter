"use client"

import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { JobList } from "@/components/JobList"
import { DottedSeparator } from "@/components/DottedSeparator"
import { Search, Filter, Plus, RefreshCw, EyeOff } from "lucide-react"

type FilterKey = "internship" | "entry" | "india" | "show_hidden"

export default function JobsPage() {
  const [jobs, setJobs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)
  const [syncing, setSyncing] = useState(false)
  const [syncResult, setSyncResult] = useState<{ added: number; skipped: number; failed: number; cached: number } | null>(null)
  const [hiddenCount, setHiddenCount] = useState<{ hidden: number; total: number } | null>(null)
  const [view, setView] = useState<"matched" | "all">("matched")

  // Filter toggles
  const [filters, setFilters] = useState<Record<FilterKey, boolean>>({
    internship: false,
    entry: false,
    india: false,
    show_hidden: false,
  })

  const buildParams = () => {
    const params: { job_type?: string; seniority?: string; eligibility?: string; show_hidden?: boolean; status?: string } = {}
    if (filters.internship) params.job_type = "internship"
    if (filters.entry) params.seniority = "entry"
    if (filters.india) params.eligibility = "india_ok"
    if (filters.show_hidden) params.show_hidden = true
    return params
  }

  const loadJobs = async () => {
    const params = buildParams()
    const data = await api.getMatchedJobs(params)
    setJobs(data)
    setLoading(false)
  }

  const loadHiddenCount = async () => {
    try {
      const data = await api.getHiddenCount()
      setHiddenCount(data)
    } catch (e) {
      console.error("Failed to load hidden count", e)
    }
  }

  useEffect(() => {
    loadJobs()
    loadHiddenCount()
  }, [view, filters.internship, filters.entry, filters.india, filters.show_hidden])

  const handleStatusChange = async (id: number, status: string) => {
    try {
      await api.changeStatus(id, status)
      await loadJobs()
      await loadHiddenCount()
    } catch (err) {
      console.error("Status change failed", err)
    }
  }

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
      await loadHiddenCount()
    } catch (err) {
      console.error("Sync failed", err)
    } finally {
      setSyncing(false)
    }
  }

  const toggleFilter = (key: FilterKey) => {
    setFilters((prev) => ({ ...prev, [key]: !prev[key] }))
  }

  const activeFilters = Object.entries(filters).filter(([, v]) => v).length
  const totalJobs = hiddenCount?.total ?? 0
  const hiddenJobs = hiddenCount?.hidden ?? 0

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
          {syncResult.cached > 0 && ` • ${syncResult.cached} cached`}
          {syncResult.failed > 0 && ` • ${syncResult.failed} failed`}
        </div>
      )}

      {/* Filter toggles */}
      <div className="flex flex-wrap gap-2 mb-2 items-center">
        <span className="text-xs text-white/50">Filters:</span>
        <ToggleButton
          active={filters.internship}
          onToggle={() => toggleFilter("internship")}
          label="Internship"
        />
        <ToggleButton
          active={filters.entry}
          onToggle={() => toggleFilter("entry")}
          label="Entry level"
        />
        <ToggleButton
          active={filters.india}
          onToggle={() => toggleFilter("india")}
          label="India eligible"
        />
        <ToggleButton
          active={filters.show_hidden}
          onToggle={() => toggleFilter("show_hidden")}
          label="Show hidden"
        />
        {activeFilters > 0 && (
          <span className="text-xs text-nothing-orange flex items-center gap-1">
            {activeFilters} active
          </span>
        )}
      </div>

      {/* Hidden count banner */}
      {!filters.show_hidden && hiddenJobs > 0 && (
        <div className="bg-white/5 border border-white/10 p-3 rounded-lg mb-4 flex items-center gap-2">
          <EyeOff size={16} className="text-white/40 shrink-0" />
          <span className="text-sm text-white/70">
            {hiddenJobs} job{hiddenJobs !== 1 ? "s" : ""} hidden by default (senior or not India-eligible or ignored)
          </span>
          <button
            onClick={() => toggleFilter("show_hidden")}
            className="ml-auto text-xs text-nothing-orange underline"
          >
            Show them
          </button>
        </div>
      )}

      <div className="flex items-center gap-2 text-xs text-white/40 mb-4">
        <Search size={14} />
        <span>Filtering {jobs.length} of {totalJobs} jobs</span>
        <span className="border-l border-white/10 px-4"></span>
        <Filter size={14} />
        <span>Sort: Match score ▾</span>
      </div>

      <DottedSeparator />

      <JobList
        jobs={jobs}
        emptyMessage="No jobs found. Sync jobs or save your profile first."
        onStatusChange={handleStatusChange}
        hideIgnored={!filters.show_hidden}
      />

      <div className="mt-8 text-center text-white/30 text-xs">
        CareerPilot • Jobs refresh on sync. Application tracking comes next.
      </div>
    </div>
  )
}

function ToggleButton({
  active,
  onToggle,
  label,
}: {
  active: boolean
  onToggle: () => void
  label: string
}) {
  return (
    <button
      onClick={onToggle}
      className={`px-3 py-1.5 rounded-lg text-xs border transition-colors ${
        active
          ? "bg-nothing-orange text-black border-nothing-orange"
          : "border-white/10 text-white/50 hover:border-white/30 hover:text-white"
      }`}
    >
      {label}
    </button>
  )
}
