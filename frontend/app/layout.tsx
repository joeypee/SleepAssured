import type { Metadata } from 'next'
import './globals.css'

export const metadata: Metadata = {
  title: 'SleepAssured',
  description: 'CBT-I sleep therapy app',
  manifest: '/manifest.json',
  themeColor: '#000000',
}

export default function RootLayout({
  children,
}: {
  children: React.ReactNode
}) {
  return (
    <html lang="en">
      <body>{children}</body>
    </html>
  )
}
