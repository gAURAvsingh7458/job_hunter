"use client"

import { useEffect, useState } from "react"
import { api } from "@/lib/api"
import { DottedSeparator } from "@/components/DottedSeparator"
import { Mail, MapPin, Percent, Clock, FileText } from "lucide-react"

interface ProfileEditorProps {
  onSave?: () => void
}

export default function ProfileEditor({ onSave }: ProfileEditorProps) {
  const [profile, setProfile] = useState<any>({
    full_name: "",
    email: "",
    location: "",
    remote_preferred: true,
    salary_min: "",
    skills: "",
    target_roles: "",
    years_experience: "",
    resume_text: "",
  })
  const [loading, setLoading] = useState(true)
  const [error, setError] = useState<string | null>(null)
  const [saving, setSaving] = useState(false)
  const [saved, setSaved] = useState(false)

  const loadProfile = async () => {
    setLoading(true)
    setError(null)
    try {
      const p: any = await api.getProfile()
      setProfile({
        ...p,
        skills: Array.isArray(p.skills) ? p.skills.join(", ") : "",
        target_roles: Array.isArray(p.target_roles) ? p.target_roles.join(", ") : "",
        salary_min: p.salary_min ?? "",
        years_experience: p.years_experience ?? "",
      })
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to load profile")
    } finally {
      setLoading(false)
    }
  }

  useEffect(() => {
    loadProfile()
  }, [])

  if (loading) {
    return (
      <div className="min-h-screen flex items-center justify-center py-24">
        <div className="text-white/50 font-doto text-lg">Loading profile…</div>
      </div>
    )
  }

  if (error) {
    return (
      <section className="card p-6 space-y-4">
        <div className="flex items-center gap-2 mb-2">
          <FileText size={18} className="text-red-500" />
          <h2 className="text-lg font-doto font-bold text-white">Resume &amp; Preferences</h2>
        </div>
        <div className="bg-red-500/10 border border-red-500/30 p-3 rounded-lg">
          <p className="text-sm text-red-200 font-body">{error}</p>
          <button
            onClick={loadProfile}
            className="mt-2 text-xs text-red underline hover:text-red/90 font-body"
          >
            Retry
          </button>
        </div>
      </section>
    )
  }

  const handleSave = async (e: React.FormEvent) => {
    e.preventDefault()
    setSaving(true)
    const payload = {
      ...profile,
      skills: profile.skills.split(",").map((s: string) => s.trim()).filter(Boolean),
      target_roles: profile.target_roles.split(",").map((s: string) => s.trim()).filter(Boolean),
      salary_min: profile.salary_min ? Number(profile.salary_min) : null,
      years_experience: profile.years_experience ? Number(profile.years_experience) : 0,
    }
    try {
      await api.updateProfile(payload)
      setSaved(true)
      setTimeout(() => setSaved(false), 2000)
      onSave?.()
    } catch (err) {
      setError(err instanceof Error ? err.message : "Failed to save profile")
    } finally {
      setSaving(false)
    }
  }

  return (
    <div className="max-w-3xl mx-auto px-6 py-8 space-y-8">
      <div className="flex items-center gap-2 mb-4">
        <FileText size={20} className="text-red" />
        <h1 className="text-3xl font-doto font-bold text-white tracking-tight">Resume &amp; Preferences</h1>
      </div>
      <p className="text-sm text-white/50 font-body">
        Your profile powers the match score. Be honest—tailoring highlights real experience, it never invents it.
      </p>
      <form onSubmit={handleSave} className="grid grid-cols-1 md:grid-cols-2 gap-6">
        <div className="space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Full name</label>
          <input
            className="input-nothing w-full"
            value={profile.full_name}
            onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
            placeholder="Ada Lovelace"
          />
        </div>
        <div className="space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Email</label>
          <div className="relative">
            <Mail size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
            <input
              className="input-nothing w-full pl-9"
              type="email"
              value={profile.email}
              onChange={(e) => setProfile({ ...profile, email: e.target.value })}
              placeholder="ada@example.com"
            />
          </div>
        </div>
        <div className="md:col-span-2 space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Location</label>
          <div className="relative">
            <MapPin size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
            <input
              className="input-nothing w-full pl-9"
              value={profile.location}
              onChange={(e) => setProfile({ ...profile, location: e.target.value })}
              placeholder="e.g. Berlin, Germany"
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Min salary</label>
          <div className="relative">
            <Percent size={16} className="absolute left-3 top-1/2 -translate-y-1/2 text-white/30" />
            <input
              className="input-nothing w-full pl-9"
              type="number"
              value={profile.salary_min}
              onChange={(e) => setProfile({ ...profile, salary_min: e.target.value })}
              placeholder="120000"
            />
          </div>
        </div>
        <div className="space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Years of experience</label>
          <input
            className="input-nothing w-full"
            type="number"
            value={profile.years_experience}
            onChange={(e) => setProfile({ ...profile, years_experience: e.target.value })}
            placeholder="3"
          />
        </div>
        <div className="md:col-span-2 space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Remote preferred</label>
          <button
            type="button"
            onClick={() =>
              setProfile({ ...profile, remote_preferred: !profile.remote_preferred })
            }
            className={`flex items-center gap-2 px-3 py-1.5 rounded-full border transition-colors ${
              profile.remote_preferred
                ? "bg-red text-black border-red"
                : "border-white/10 text-white/60 hover:border-white/30"
            } font-body`}
          >
            {profile.remote_preferred ? "ON" : "OFF"}
          </button>
        </div>
        <div className="md:col-span-2 space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Skills (comma separated)</label>
          <input
            className="input-nothing w-full"
            value={profile.skills}
            onChange={(e) => setProfile({ ...profile, skills: e.target.value })}
            placeholder="python, fastapi, postgresql, docker, llm, rag"
          />
        </div>
        <div className="md:col-span-2 space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Target roles</label>
          <input
            className="input-nothing w-full"
            value={profile.target_roles}
            onChange={(e) => setProfile({ ...profile, target_roles: e.target.value })}
            placeholder="backend engineer, ml engineer, ai engineer"
          />
        </div>
        <div className="md:col-span-2 space-y-3">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider font-body">Resume text (paste)</label>
          <textarea
            className="input-nothing w-full min-h-[160px] resize-y"
            value={profile.resume_text}
            onChange={(e) => setProfile({ ...profile, resume_text: e.target.value })}
            placeholder="Paste your resume text here…"
          />
        </div>
        <div className="md:col-span-2 flex gap-3">
          <button
            type="submit"
            disabled={saving}
            className="flex-1 bg-red text-black font-medium py-3 rounded-lg hover:bg-red/90 transition-colors disabled:opacity-50 disabled:cursor-not-allowed font-body"
          >
            {saving ? "Saving…" : "Save profile"}
          </button>
          {saved && (
            <span className="text-xs text-green-400 flex items-center gap-1 mt-1 font-body">
              ✓ Saved
            </span>
          )}
        </div>
      </form>
      {saved && (
        <div className="mt-4 text-xs text-green-400 font-body">
          Profile saved. Your matches will refresh automatically.
        </div>
      )}
    </div>
  )
}


