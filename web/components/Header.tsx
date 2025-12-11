"use client"

import { Bell, Search, User } from "lucide-react"
import { ThemeToggle } from "./ThemeToggle"
import { Button } from "./ui/button"

export function Header() {
    return (
        <header className="h-16 border-b border-border bg-card/50 backdrop-blur-xl px-6 flex items-center justify-between sticky top-0 z-10 transition-colors duration-300">
            <div className="flex items-center gap-4 flex-1">
                <div className="md:hidden font-bold text-xl bg-gradient-to-r from-green-600 to-emerald-600 bg-clip-text text-transparent">
                    Cerebro
                </div>

                <div className="hidden md:flex items-center gap-2 px-4 py-2 bg-secondary/50 rounded-full w-96 border border-border focus-within:ring-2 focus-within:ring-primary/20 transition-all">
                    <Search className="w-4 h-4 text-muted-foreground" />
                    <input
                        type="text"
                        placeholder="Search news, symbols, or topics..."
                        suppressHydrationWarning
                        className="bg-transparent border-none outline-none text-sm w-full placeholder:text-muted-foreground"
                    />
                </div>
            </div>

            <div className="flex items-center gap-2 md:gap-4">
                <ThemeToggle />
            </div>
        </header>
    )
}
