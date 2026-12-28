import type { Metadata } from "next"
import { Inter } from "next/font/google"
import Sidebar from "@/components/Sidebar"
import { Background } from "@/components/Background"
import "./globals.css"

const inter = Inter({ subsets: ["latin"], variable: "--font-inter", display: "swap" })

export const metadata: Metadata = {
  title: "CareerPilot",
  description: "AI-powered job-hunt autopilot",
}

export default function RootLayout({ children }: { children: React.ReactNode }) {
  return (
    <html lang="en" className="h-full">
      <body className={`h-full ${inter.variable}`}>
        <Background />
        <Sidebar />
        <main className="ml-20 pt-8 pb-12 max-w-5xl mx-auto w-full px-6">
          {children}
        </main>
      </body>
    </html>
  )
}
