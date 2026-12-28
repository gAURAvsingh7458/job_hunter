import { useState, useEffect } from "react"
import { api } from "@/lib/api"
import { Mail, MapPin, Percent, Clock, FileText } from "lucide-react"

interface ProfileEditorProps {
  onSave?: () => void
}

export function ProfileEditor({ onSave }: ProfileEditorProps) {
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
    await api.updateProfile(payload)
    setSaved(true)
    setSaving(false)
    setTimeout(() => setSaved(false), 2000)
    onSave?.()
  }

  if (loading) return <div className="text-white/50">Loading profile…</div>

  if (error) {
    return (
      <section className="card p-6 space-y-4">
        <div className="flex items-center gap-2 mb-2">
          <FileText size={18} className="text-red-500" />
          <h2 className="text-lg font-semibold text-white">Resume &amp; Preferences</h2>
        </div>
        <div className="bg-red-500/10 border border-red-500/30 p-3 rounded-lg">
          <p className="text-sm text-red-200">{error}</p>
          <button
            onClick={loadProfile}
            className="mt-2 text-xs text-nothing-orange underline hover:text-orange-400"
          >
            Retry
          </button>
        </div>
      </section>
    )
  }

  return (
    <section className="card p-6 space-y-6">
      <div className="flex items-center gap-2 mb-2">
        <FileText size={18} className="text-nothing-orange" />
        <h2 className="text-lg font-semibold text-white">Resume &amp; Preferences</h2>
      </div>
      <p className="text-sm text-white/50">
        Your profile powers the match score. Be honest—tailoring highlights real experience, it never invents it.
      </p>
      <form onSubmit={handleSave} className="grid grid-cols-1 md:grid-cols-2 gap-4">
        <div className="space-y-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Full name</label>
          <input
            className="input-nothing w-full"
            value={profile.full_name}
            onChange={(e) => setProfile({ ...profile, full_name: e.target.value })}
            placeholder="Ada Lovelace"
          />
        </div>
        <div className="space-y-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Email</label>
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
        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Location</label>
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
        <div className="space-y-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Min salary (USD)</label>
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
        <div className="space-y-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Years of experience</label>
          <input
            className="input-nothing w-full"
            type="number"
            value={profile.years_experience}
            onChange={(e) => setProfile({ ...profile, years_experience: e.target.value })}
            placeholder="3"
          />
        </div>
        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Remote preferred</label>
          <button
            type="button"
            onClick={() =>
              setProfile({ ...profile, remote_preferred: !profile.remote_preferred })
            }
            className={`flex items-center gap-2 px-3 py-1.5 rounded-full border transition-colors ${
              profile.remote_preferred
                ? "bg-nothing-orange text-black border-nothing-orange"
                : "border-white/10 text-white/60 hover:border-white/30"
            }`}
          >
            {profile.remote_preferred ? "ON" : "OFF"}
          </button>
        </div>
        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Skills (comma separated)</label>
          <input
            className="input-nothing w-full"
            value={profile.skills}
            onChange={(e) => setProfile({ ...profile, skills: e.target.value })}
            placeholder="python, fastapi, postgresql, docker, llm, rag"
          />
        </div>
        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Target roles</label>
          <input
            className="input-nothing w-full"
            value={profile.target_roles}
            onChange={(e) => setProfile({ ...profile, target_roles: e.target.value })}
            placeholder="backend engineer, ml engineer, ai engineer"
          />
        </div>
        <div className="space-y-2 md:col-span-2">
          <label className="text-xs font-medium text-white/70 uppercase tracking-wider">Resume text (paste)</label>
          <textarea
            className="input-nothing w-full min-h-[120px] resize-y"
            value={profile.resume_text}
            onChange={(e) => setProfile({ ...profile, resume_text: e.target.value })}
            placeholder="Paste your resume text here…"
          />
        </div>
        <div className="md:col-span-2 flex gap-3">
          <button
            type="submit"
            disabled={saving}
            className="flex-1 bg-nothing-orange text-black font-medium py-3 rounded-lg hover:bg-orange-400 disabled:opacity-50 transition-colors disabled:cursor-not-allowed"
          >
            {saving ? "Saving…" : "Save profile"}
          </button>
          {saved && (
            <span className="text-xs text-green-400 flex items-center gap-1 mt-1">
              ✓ Saved
            </span>
          )}
        </div>
      </form>
    </section>
  )
}
