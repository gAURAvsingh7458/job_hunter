"use client"

import { usePathname } from "next/navigation"

const NAV_ITEMS = [
  { href: "/", label: "Home", icon: "home" },
  { href: "/jobs", label: "Jobs", icon: "briefcase" },
  { href: "/tracker", label: "Tracker", icon: "layers" },
  { href: "/profile", label: "Profile", icon: "user" },
]

export default function Sidebar() {
  const pathname = usePathname()

  return (
    <>
      {/* Desktop left sidebar */}
      <aside className="hidden md:flex fixed left-0 top-0 h-full w-20 border-r border-white/10 z-50 flex flex-col items-center pt-8 pb-4 gap-2">
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href
          return (
            <a
              key={item.href}
              href={item.href}
              className={`flex flex-col items-center gap-1 p-2 rounded-lg transition-colors ${
                isActive
                  ? "bg-red/10 text-red border border-red/30"
                  : "text-white/50 hover:text-white hover:bg-white/5"
              }`}
              title={item.label}
            >
              <span className="text-[10px] font-doto font-bold uppercase tracking-wider">
                {item.icon}
              </span>
              <span className="text-[10px]">{item.label}</span>
            </a>
          )
        })}
      </aside>

      {/* Mobile bottom bar */}
      <nav
        className="md:hidden fixed bottom-0 left-0 right-0 h-16 border-t border-white/10 bg-black/80 backdrop-blur z-50 flex items-center justify-around px-4"
      >
        {NAV_ITEMS.map((item) => {
          const isActive = pathname === item.href
          return (
            <a
              key={item.href}
              href={item.href}
              className={`flex flex-col items-center gap-1 p-2 transition-colors ${
                isActive ? "text-red" : "text-white/50 hover:text-white"
              }`}
            >
              <span className="text-[10px] font-doto font-bold uppercase tracking-wider">
                {item.icon}
              </span>
              <span className="text-[8px]">{item.label}</span>
            </a>
          )
        })}
      </nav>
    </>
  )
}
