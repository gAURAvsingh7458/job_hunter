import Link from "next/link"
import { ArrowRight, Clock, MapPin } from "lucide-react"

interface JobCardProps {
  job: {
    id: number
    title: string
    company: string
    location?: string | null
    remote?: boolean
    salary_min?: number | null
    salary_max?: number | null
    salary_currency?: string | null
    match_score?: number | null
    match_explanation?: string[] | null
    posted_at?: string | null
    source?: string
    url: string
    status?: string | null
  }
  onStatusChange?: (id: number, status: string) => void
  hideIgnored?: boolean
}

const STATUS_LABELS: Record<string, string> = {
  new: "New",
  shortlisted: "Shortlisted",
  applied: "Applied",
  interview: "Interview",
  offer: "Offer",
  rejected: "Rejected",
  ignored: "Ignored",
}

const STATUS_COLORS: Record<string, string> = {
  new: "border-white/10 text-white/50",
  shortlisted: "border-red/30 text-red bg-red/10",
  applied: "border-blue-500 text-blue-500 bg-blue-500/10",
  interview: "border-purple-500 text-purple-500 bg-purple-500/10",
  offer: "border-green-500 text-green-500 bg-green-500/10",
  rejected: "border-red-500 text-red-500 bg-red-500/10",
  ignored: "border-gray-500 text-gray-500 bg-gray-500/10",
}

export function JobCard({ job, onStatusChange, hideIgnored = false }: JobCardProps) {
  const score = job.match_score ?? 0
  const scoreColor =
    score >= 70
      ? "bg-red/10 text-red border-red/30"
      : score >= 40
        ? "bg-white/5 text-white/60 border-white/10"
        : "bg-white/5 text-white/30 border-white/5"

  const status = job.status || "new"
  const statusColor = STATUS_COLORS[status] || STATUS_COLORS.new

  const hasSalary = job.salary_min != null && job.salary_max != null

  // If hiding ignored and job is ignored, don't render
  if (hideIgnored && status === "ignored") {
    return null
  }

  return (
    <article className="group card p-5 hover:border-red/50 transition-colors">
      <div className="flex flex-col md:flex-row md:items-center gap-4 mb-3">
        <div className="flex-1">
          <div className="flex items-center gap-2 text-xs text-nothing-muted mb-1 uppercase tracking-wider font-body">
            <span className="flex items-center gap-1">
              <Clock size={10} />
              {job.source}
            </span>
            {job.posted_at && (
              <span>
                • {new Date(job.posted_at).toLocaleDateString(undefined, {
                  month: "short",
                  day: "numeric",
                })}
              </span>
            )}
          </div>
          <h3 className="text-xl font-doto font-bold text-white hover:text-red transition-colors cursor-pointer">
            {job.title}
          </h3>
          <div className="flex items-center gap-2 text-sm text-nothing-muted mt-1 font-body">
            <MapPin size={14} className="shrink-0" />
            {job.remote ? "Remote" : job.location || "Location not listed"}
          </div>
          <div className="flex items-center gap-2 mt-2">
            <span
              className={`px-2 py-0.5 rounded text-xs font-medium border ${statusColor} font-body`}
            >
              {STATUS_LABELS[status] || status}
            </span>
            <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${scoreColor} font-body`}>
              {score}% match
            </span>
          </div>
        </div>

        <div className="flex flex-col items-end gap-1 w-full md:w-auto">
          <div className="flex flex-col items-end gap-1 w-full">
            {onStatusChange && (
              <div className="flex gap-1 w-full">
                <button
                  onClick={() => onStatusChange(job.id, "shortlisted")}
                  disabled={status === "shortlisted"}
                  className="text-xs font-medium border border-white/10 px-2 py-1 rounded hover:bg-white/5 transition-colors disabled:opacity-50 font-body"
                >
                  Shortlist
                </button>
                <button
                  onClick={() => onStatusChange(job.id, "applied")}
                  disabled={status === "applied"}
                  className="text-xs font-medium border border-white/10 px-2 py-1 rounded hover:bg-white/5 transition-colors disabled:opacity-50 font-body"
                >
                  Applied
                </button>
                <button
                  onClick={() => onStatusChange(job.id, "ignored")}
                  disabled={status === "ignored"}
                  className="text-xs font-medium border border-white/10 px-2 py-1 rounded hover:bg-white/5 transition-colors disabled:opacity-50 font-body"
                >
                  Ignore
                </button>
              </div>
            )}
          </div>
          <div className="mt-2">
            <Link
              href={job.url}
              target="_blank"
              rel="noopener noreferrer"
              className="flex items-center gap-1 text-xs text-nothing-muted hover:text-red transition-colors font-body"
            >
              Open posting <ArrowRight size={12} />
            </Link>
          </div>
        </div>
      </div>

      {job.match_explanation && job.match_explanation.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {job.match_explanation.map((reason, i) => (
            <span key={i} className="tag font-body">
              {reason}
            </span>
          ))}
        </div>
      )}
    </article>
  )
}
