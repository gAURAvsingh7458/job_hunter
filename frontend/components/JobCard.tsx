import Link from "next/link"
import { ArrowRight, Clock, MapPin, DollarSign } from "lucide-react"

interface JobCardProps {
  job: {
    id: number
    title: string
    company: string
    location?: string | null
    remote?: boolean
    salary_min?: number | null
    salary_max?: number | null
    match_score?: number | null
    match_explanation?: string[] | null
    posted_at?: string | null
    source?: string
    url: string
  }
}

export function JobCard({ job }: JobCardProps) {
  const score = job.match_score ?? 0
  const scoreColor =
    score >= 70
      ? "bg-nothing-orange/10 text-nothing-orange border-nothing-orange/30"
      : score >= 40
        ? "bg-white/5 text-white/60 border-white/10"
        : "bg-white/5 text-white/30 border-white/5"

  return (
    <article className="group card p-5 hover:border-nothing-orange/50 transition-colors">
      <div className="flex flex-col md:flex-row md:items-center gap-4 mb-3">
        <div className="flex-1">
          <div className="flex items-center gap-2 text-xs text-nothing-muted mb-1 uppercase tracking-wider">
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
          <Link
            href={`/jobs/${job.id}`}
            className="text-xl font-medium text-white hover:text-nothing-orange transition-colors"
          >
            {job.title}
          </Link>
          <div className="flex items-center gap-2 text-sm text-nothing-muted mt-1">
            <MapPin size={14} className="shrink-0" />
            {job.remote ? "Remote" : job.location || "Location not listed"}
          </div>
        </div>

        <div className="flex flex-col items-end gap-1">
          <span className={`px-3 py-1 rounded-full text-xs font-semibold border ${scoreColor}`}>
            {score}% match
          </span>
          {job.salary_min && job.salary_max && (
            <div className="flex items-center gap-1 text-sm text-white">
              <DollarSign size={14} className="text-nothing-orange" />
              ${(job.salary_min / 1000).toFixed(0)}k – ${(job.salary_max / 1000).toFixed(0)}k
            </div>
          )}
          <Link
            href={job.url}
            target="_blank"
            rel="noopener noreferrer"
            className="flex items-center gap-1 text-xs text-nothing-muted hover:text-nothing-orange transition-colors mt-1"
          >
            View original <ArrowRight size={12} />
          </Link>
        </div>
      </div>

      {job.match_explanation && job.match_explanation.length > 0 && (
        <div className="flex flex-wrap gap-2 mb-3">
          {job.match_explanation.map((reason, i) => (
            <span key={i} className="tag">
              {reason}
            </span>
          ))}
        </div>
      )}
    </article>
  )
}
