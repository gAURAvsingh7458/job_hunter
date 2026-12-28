import Link from "next/link"
import { ArrowRight } from "lucide-react"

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
  const status = job.status || "new"
  const statusColor = STATUS_COLORS[status] || STATUS_COLORS.new

  const hasSalary = job.salary_min != null && job.salary_max != null

  // If hiding ignored and job is ignored, don't render
  if (hideIgnored && status === "ignored") {
    return null
  }

  const btn =
    "border border-white/15 rounded-md py-1.5 text-xs hover:border-red hover:text-red disabled:bg-red disabled:border-red disabled:text-white"

  return (
    <article className="group relative isolate h-full">
      <div aria-hidden className="absolute inset-0 -z-10 translate-x-3 translate-y-3 rounded-2xl border border-white/10 bg-black" />
      <div aria-hidden className="absolute inset-0 -z-10 translate-x-1.5 translate-y-1.5 rounded-2xl border border-white/20 bg-black transition-colors group-hover:border-red" />
      <div className="card h-full min-h-[18rem] sm:aspect-square p-4 flex flex-col gap-2">
        <div className="flex items-start justify-between">
          <span className={`font-doto text-3xl font-extrabold ${score >= 60 ? "text-red" : "text-white"}`}>
            {score}%
          </span>
          <span className={`px-2 py-0.5 rounded text-xs border ${statusColor}`}>
            {STATUS_LABELS[status] || status}
          </span>
        </div>
        <h3 className="font-semibold leading-snug line-clamp-3" title={job.title}>{job.title}</h3>
        <p className="text-xs text-nothing-muted line-clamp-2">
          {job.company} · {job.location || (job.remote ? "Remote" : "Location not listed")}
        </p>
        {hasSalary && (
          <p className="text-xs">
            {job.salary_currency} {job.salary_min!.toLocaleString()}–{job.salary_max!.toLocaleString()}
          </p>
        )}
        <p className="text-xs text-white/50 line-clamp-2" title={job.match_explanation?.join(" · ")}>
          {job.match_explanation?.join(" · ")}
        </p>
        <div className="mt-auto space-y-2">
          {onStatusChange && (
            <div className="grid grid-cols-3 gap-1">
              {[["shortlisted", "Shortlist"], ["applied", "Applied"], ["ignored", "Ignore"]].map(([value, label]) => (
                <button key={value} className={btn} disabled={status === value} onClick={() => onStatusChange(job.id, value)}>
                  {label}
                </button>
              ))}
            </div>
          )}
          <Link href={job.url} target="_blank" rel="noopener noreferrer" className="flex items-center gap-1 text-xs text-nothing-muted hover:text-red">
            Open posting <ArrowRight size={12} />
          </Link>
        </div>
      </div>
    </article>
  )
}
