"use client"

import Link from "next/link"
import { usePathname } from "next/navigation"
import { LayoutDashboard, TrendingUp, Settings } from "lucide-react"

const sidebarItems = [
    { icon: LayoutDashboard, label: "Dashboard", href: "/" },
    { icon: TrendingUp, label: "Analytics", href: "/analytics" },
    { icon: Settings, label: "Settings", href: "/settings" },
]

export function Sidebar() {
    const pathname = usePathname()

    return (
        <aside className="w-64 border-r border-border bg-card/50 backdrop-blur-xl hidden md:flex flex-col h-screen sticky top-0">
            <div className="p-6">
                <h1 className="text-2xl font-bold bg-gradient-to-r from-green-600 to-emerald-600 dark:from-green-400 dark:to-emerald-400 bg-clip-text text-transparent">
                    Cerebro
                </h1>
                <p className="text-xs text-muted-foreground mt-1">Stock Intelligence</p>
            </div>

            <nav className="flex-1 px-4 space-y-2">
                {sidebarItems.map((item) => {
                    const isActive = pathname === item.href

                    return (
                        <Link
                            key={item.href}
                            href={item.href}
                            className={`flex items-center gap-3 px-4 py-3 rounded-xl transition-all duration-200 group ${isActive
                                ? "bg-primary text-primary-foreground shadow-lg shadow-green-500/20"
                                : "hover:bg-accent hover:text-accent-foreground text-muted-foreground cursor-pointer"
                                }`}
                        >
                            <item.icon className="w-5 h-5 transition-colors" />
                            <span className="font-medium">{item.label}</span>
                        </Link>
                    )
                })}
            </nav>

            <div className="p-4 border-t border-border">
                <div className="text-xs text-center text-muted-foreground">
                    v1.0.0
                </div>
            </div>
        </aside>
    )
}
