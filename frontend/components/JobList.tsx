import { JobCard } from "./JobCard"

interface JobListProps {
  jobs: JobCardProps["job"][]
  emptyMessage?: string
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
    match_score?: number | null
    match_explanation?: string[] | null
    posted_at?: string | null
    source?: string
    url: string
  }
}

export function JobList({ jobs, emptyMessage = "No jobs found." }: JobListProps) {
  if (jobs.length === 0) {
    return (
      <div className="flex flex-col items-center justify-center py-20 text-center">
        <p className="text-white/50">{emptyMessage}</p>
      </div>
    )
  }

  return (
    <div className="space-y-0">
      {jobs.map((job) => (
        <JobCard key={job.id} job={job} />
      ))}
      {/* Dotted separators between cards via border-bottom on card, handled in JobCard hover group */}
    </div>
  )
}
