'use client'

import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { Label } from "@/components/ui/label"
import { Switch } from "@/components/ui/switch"
import { useTheme } from "next-themes"
import { Moon, Sun, Monitor, ShieldCheck, Database } from "lucide-react"

export default function SettingsPage() {
    const { theme, setTheme } = useTheme()

    return (
        <div className="container py-8 space-y-8 animate-in fade-in duration-500 max-w-4xl mx-auto">
            <div>
                <h1 className="text-3xl font-bold tracking-tight mb-2">Settings</h1>
                <p className="text-muted-foreground">Manage your preferences and system configuration.</p>
            </div>

            {/* Appearance Section */}
            <Card className="dashboard-card">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <Monitor className="h-5 w-5" />
                        Appearance
                    </CardTitle>
                    <CardDescription>Customize the look and feel of the application.</CardDescription>
                </CardHeader>
                <CardContent className="space-y-6">
                    <div className="flex items-center justify-between">
                        <div className="space-y-1">
                            <Label className="text-base">Theme Mode</Label>
                            <p className="text-sm text-muted-foreground">Select your preferred color theme.</p>
                        </div>
                        <div className="flex items-center gap-2 p-1 bg-secondary rounded-lg border border-border">
                            <button
                                onClick={() => setTheme('light')}
                                className={`p-2 rounded-md transition-all ${theme === 'light' ? 'bg-background shadow-sm text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                                title="Light Mode"
                            >
                                <Sun className="h-5 w-5" />
                            </button>
                            <button
                                onClick={() => setTheme('system')}
                                className={`p-2 rounded-md transition-all ${theme === 'system' ? 'bg-background shadow-sm text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                                title="System Mode"
                            >
                                <Monitor className="h-5 w-5" />
                            </button>
                            <button
                                onClick={() => setTheme('dark')}
                                className={`p-2 rounded-md transition-all ${theme === 'dark' ? 'bg-background shadow-sm text-foreground' : 'text-muted-foreground hover:text-foreground'}`}
                                title="Dark Mode"
                            >
                                <Moon className="h-5 w-5" />
                            </button>
                        </div>
                    </div>
                </CardContent>
            </Card>

            {/* System Status */}
            <Card className="dashboard-card">
                <CardHeader>
                    <CardTitle className="flex items-center gap-2">
                        <ShieldCheck className="h-5 w-5" />
                        System Status
                    </CardTitle>
                    <CardDescription>Current status of application components.</CardDescription>
                </CardHeader>
                <CardContent className="space-y-4">
                    <div className="flex items-center justify-between border-b border-border pb-4 last:border-0 last:pb-0">
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-full bg-green-100 dark:bg-green-900/30 text-green-600 dark:text-green-400">
                                <Database className="h-4 w-4" />
                            </div>
                            <div>
                                <p className="font-medium">SQLite Database</p>
                                <p className="text-xs text-muted-foreground">Local News Storage</p>
                            </div>
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse"></span>
                            <span className="text-sm font-medium text-green-600 dark:text-green-400">Connected</span>
                        </div>
                    </div>

                    <div className="flex items-center justify-between border-b border-border pb-4 last:border-0 last:pb-0">
                        <div className="flex items-center gap-3">
                            <div className="p-2 rounded-full bg-blue-100 dark:bg-blue-900/30 text-blue-600 dark:text-blue-400">
                                <Activity className="h-4 w-4" />
                            </div>
                            <div>
                                <p className="font-medium">Backend Services</p>
                                <p className="text-xs text-muted-foreground">Python Scraper & Sentiment Engine</p>
                            </div>
                        </div>
                        <div className="flex items-center gap-2">
                            <span className="h-2 w-2 rounded-full bg-green-500 animate-pulse"></span>
                            <span className="text-sm font-medium text-green-600 dark:text-green-400">Running</span>
                        </div>
                    </div>
                </CardContent>
            </Card>

            <div className="text-center text-xs text-muted-foreground pt-4">
                News Bot Scanner v1.0.0 • Last Updated: Dec 2025
            </div>
        </div>
    )
}

function Activity(props: any) {
    return (
        <svg
            {...props}
            xmlns="http://www.w3.org/2000/svg"
            width="24"
            height="24"
            viewBox="0 0 24 24"
            fill="none"
            stroke="currentColor"
            strokeWidth="2"
            strokeLinecap="round"
            strokeLinejoin="round"
        >
            <path d="M22 12h-4l-3 9L9 3l-3 9H2" />
        </svg>
    )
}
