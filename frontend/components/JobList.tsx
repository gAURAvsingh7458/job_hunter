import { JobCard } from "./JobCard"

interface JobListProps {
  jobs: JobCardProps["job"][]
  emptyMessage?: string
  onStatusChange?: (id: number, status: string) => void
  hideIgnored?: boolean
}

type JobCardProps = {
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

export function JobList({
  jobs,
  emptyMessage = "No jobs found.",
  onStatusChange,
  hideIgnored = false,
}: JobListProps) {
  const visibleJobs = hideIgnored
    ? jobs.filter((j) => j.status !== "ignored")
    : jobs

  if (visibleJobs.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <p className="text-white/50 font-body">{emptyMessage}</p>
      </div>
    )
  }

  return (
    <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-3 gap-7 pr-3 pb-3">
      {visibleJobs.map((job) => (
        <JobCard
          key={job.id}
          job={job}
          onStatusChange={onStatusChange}
          hideIgnored={hideIgnored}
        />
      ))}
    </div>
  )
}
