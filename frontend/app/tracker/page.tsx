"use client"

import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DottedSeparator } from "@/components/DottedSeparator"
import { JobList } from "@/components/JobList"
import { Clock, Mail, Briefcase, Users, Award, X, Eye } from "lucide-react"

const STATUS_GROUPS = [
  { key: "new", label: "New", icon: Clock, color: "text-white/50" },
  { key: "shortlisted", label: "Shortlisted", icon: Eye, color: "text-nothing-orange" },
  { key: "applied", label: "Applied", icon: Briefcase, color: "text-blue-500" },
  { key: "interview", label: "Interview", icon: Users, color: "text-purple-500" },
  { key: "offer", label: "Offer", icon: Award, color: "text-green-500" },
  { key: "rejected", label: "Rejected", icon: X, color: "text-red-500" },
  { key: "ignored", label: "Ignored", icon: X, color: "text-gray-500" },
]

export default function TrackerPage() {
  const [jobs, setJobs] = useState<any[]>([])
  const [loading, setLoading] = useState(true)

  useEffect(() => {
    api.getTracker()
      .then((data: any) => setJobs(data))
      .finally(() => setLoading(false))
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center py-24">
        <div className="text-white/50">Loading tracker…</div>
      </div>
    )
  }

  // Group jobs by status
  const grouped: Record<string, any[]> = {}
  jobs.forEach((j) => {
    const status = j.status || "new"
    if (!grouped[status]) grouped[status] = []
    grouped[status].push(j)
  })

  return (
    <div className="min-h-screen px-6 py-8 max-w-5xl mx-auto space-y-8">
      <div className="flex items-center justify-between border-b border-dotted border-white/10 pb-6">
        <div>
          <h1 className="text-2xl font-bold text-white tracking-tight">Application Tracker</h1>
          <p className="text-sm text-white/50 mt-1">
            Your jobs grouped by application status.
          </p>
        </div>
        <a
          href="/jobs"
          className="text-xs font-medium text-nothing-orange hover:underline flex items-center gap-1"
        >
          <Eye size={14} /> Back to job feed
        </a>
      </div>

      {STATUS_GROUPS.map((group) => {
        const groupJobs = grouped[group.key] || []
        return (
          <section key={group.key} className="space-y-3">
            <div className="flex items-center gap-2 mb-2">
              <group.icon size={16} className={`${group.color} shrink-0`} />
              <h2 className="text-sm font-medium text-white uppercase tracking-wider">
                {group.label}
              </h2>
              <span className="text-xs font-medium bg-white/5 border border-white/10 px-2 py-0.5 rounded">
                {groupJobs.length}
              </span>
            </div>
            <div className="space-y-2">
              {groupJobs.map((job) => (
                <article
                  key={job.id}
                  className="card p-4 border-dotted-b border-white/5 flex items-center justify-between"
                >
                  <div className="flex-1">
                    <h3 className="text-base font-medium text-white">{job.title}</h3>
                    <p className="text-sm text-white/60">{job.company}</p>
                    <div className="flex items-center gap-2 text-xs text-white/40 mt-1">
                      <span>{job.remote ? "Remote" : job.location || "—"}</span>
                      {job.match_score != null && (
                        <span>{job.match_score}% match</span>
                      )}
                    </div>
                  </div>
                </article>
              ))}
              {groupJobs.length === 0 && (
                <div className="text-xs text-white/40 italic">No jobs</div>
              )}
            </div>
          </section>
        )
      })}

      <DottedSeparator />
      <div className="text-center text-white/30 text-xs">
        CareerPilot • Update status from the Job Feed page.
      </div>
    </div>
  )
}
