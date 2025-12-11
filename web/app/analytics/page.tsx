'use client'

import { useState, useEffect } from 'react'
import { Card, CardContent, CardHeader, CardTitle, CardDescription } from "@/components/ui/card"
import { LineChart, Line, XAxis, YAxis, CartesianGrid, Tooltip, ResponsiveContainer, BarChart, Bar, PieChart, Pie, Cell } from 'recharts'
import { TrendingUp, BarChart2, PieChart as PieIcon, Activity } from 'lucide-react'

interface AnalyticsData {
    sentimentTrend: Array<{ date: string; avg_sentiment: number; count: number }>
    sourceStats: Array<{ name: string; value: number; avg_sentiment: number }>
    sentimentDist: Array<{ name: string; value: number; color: string }>
    symbolStats: Array<{ name: string; value: number; sentiment: number }>
}

export default function AnalyticsPage() {
    const [data, setData] = useState<AnalyticsData | null>(null)
    const [loading, setLoading] = useState(true)

    useEffect(() => {
        fetch('/api/analytics')
            .then(res => res.json())
            .then(data => {
                setData(data)
                setLoading(false)
            })
            .catch(err => {
                console.error("Failed to fetch analytics:", err)
                setLoading(false)
            })
    }, [])

    if (loading) {
        return (
            <div className="flex items-center justify-center min-h-screen text-muted-foreground">
                Loading analytics...
            </div>
        )
    }

    if (!data) return null

    const totalArticles = data.sentimentDist.reduce((acc, curr) => acc + curr.value, 0)
    const avgDailySentiment = data.sentimentTrend.length > 0
        ? (data.sentimentTrend.reduce((acc, curr) => acc + curr.avg_sentiment, 0) / data.sentimentTrend.length).toFixed(2)
        : 0

    return (
        <div className="container py-8 space-y-8 animate-in fade-in duration-500">
            <div>
                <h1 className="text-3xl font-bold tracking-tight mb-2">Analytics Dashboard</h1>
                <p className="text-muted-foreground">Insights from news sentiment and coverage.</p>
            </div>

            {/* KPI Cards */}
            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-4">
                <Card className="dashboard-card">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Total Articles Scanned</CardTitle>
                        <Activity className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{totalArticles}</div>
                        <p className="text-xs text-muted-foreground">All time database records</p>
                    </CardContent>
                </Card>

                <Card className="dashboard-card">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Avg. Sentiment (7d)</CardTitle>
                        <TrendingUp className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className={`text-2xl font-bold ${Number(avgDailySentiment) > 0 ? 'text-green-500' : 'text-red-500'}`}>
                            {Number(avgDailySentiment) > 0 ? '+' : ''}{avgDailySentiment}
                        </div>
                        <p className="text-xs text-muted-foreground">Average compound score</p>
                    </CardContent>
                </Card>

                <Card className="dashboard-card">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Top Source</CardTitle>
                        <BarChart2 className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold truncate">{data.sourceStats[0]?.name || 'N/A'}</div>
                        <p className="text-xs text-muted-foreground">{data.sourceStats[0]?.value || 0} articles</p>
                    </CardContent>
                </Card>

                <Card className="dashboard-card">
                    <CardHeader className="flex flex-row items-center justify-between space-y-0 pb-2">
                        <CardTitle className="text-sm font-medium">Most Mentioned</CardTitle>
                        <PieIcon className="h-4 w-4 text-muted-foreground" />
                    </CardHeader>
                    <CardContent>
                        <div className="text-2xl font-bold">{data.symbolStats[0]?.name || 'N/A'}</div>
                        <p className="text-xs text-muted-foreground">{data.symbolStats[0]?.value || 0} mentions</p>
                    </CardContent>
                </Card>
            </div>

            <div className="grid gap-4 md:grid-cols-2 lg:grid-cols-7">
                {/* Sentiment Trend Chart */}
                <Card className="col-span-4 dashboard-card">
                    <CardHeader>
                        <CardTitle>Sentiment Trend (7 Days)</CardTitle>
                        <CardDescription>Daily average sentiment score over time.</CardDescription>
                    </CardHeader>
                    <CardContent className="pl-2">
                        <div className='h-[300px] w-full'>
                            <ResponsiveContainer width="100%" height="100%">
                                <LineChart data={data.sentimentTrend}>
                                    <CartesianGrid strokeDasharray="3 3" opacity={0.1} />
                                    <XAxis
                                        dataKey="date"
                                        stroke="#888888"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                        tickFormatter={(value) => new Date(value).toLocaleDateString(undefined, { weekday: 'short' })}
                                    />
                                    <YAxis
                                        stroke="#888888"
                                        fontSize={12}
                                        tickLine={false}
                                        axisLine={false}
                                        domain={[-1, 1]}
                                    />
                                    <Tooltip
                                        contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', borderRadius: '8px' }}
                                        itemStyle={{ color: 'hsl(var(--foreground))' }}
                                    />
                                    <Line
                                        type="monotone"
                                        dataKey="avg_sentiment"
                                        stroke="hsl(var(--primary))"
                                        strokeWidth={2}
                                        dot={{ fill: 'hsl(var(--primary))' }}
                                    />
                                </LineChart>
                            </ResponsiveContainer>
                        </div>
                    </CardContent>
                </Card>

                {/* Sentiment Distribution */}
                <Card className="col-span-3 dashboard-card">
                    <CardHeader>
                        <CardTitle>Overall Sentiment</CardTitle>
                        <CardDescription>Distribution of news sentiment.</CardDescription>
                    </CardHeader>
                    <CardContent>
                        <div className='h-[300px] w-full flex items-center justify-center'>
                            <ResponsiveContainer width="100%" height="100%">
                                <PieChart>
                                    <Pie
                                        data={data.sentimentDist}
                                        cx="50%"
                                        cy="50%"
                                        innerRadius={60}
                                        outerRadius={80}
                                        paddingAngle={5}
                                        dataKey="value"
                                    >
                                        {data.sentimentDist.map((entry, index) => (
                                            <Cell key={`cell-${index}`} fill={entry.color} strokeWidth={0} />
                                        ))}
                                    </Pie>
                                    <Tooltip
                                        contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', borderRadius: '8px' }}
                                        itemStyle={{ color: 'hsl(var(--foreground))' }}
                                    />
                                </PieChart>
                            </ResponsiveContainer>
                        </div>
                        <div className="flex justify-center gap-4 text-sm text-muted-foreground">
                            <div className="flex items-center gap-1"><div className="w-3 h-3 rounded-full bg-green-400"></div>Positive</div>
                            <div className="flex items-center gap-1"><div className="w-3 h-3 rounded-full bg-yellow-400"></div>Neutral</div>
                            <div className="flex items-center gap-1"><div className="w-3 h-3 rounded-full bg-red-400"></div>Negative</div>
                        </div>
                    </CardContent>
                </Card>
            </div>

            {/* Top Symbols */}
            <Card className="dashboard-card">
                <CardHeader>
                    <CardTitle>Top Mentioned Symbols</CardTitle>
                    <CardDescription>Stocks with the most news coverage recently.</CardDescription>
                </CardHeader>
                <CardContent>
                    <div className='h-[300px] w-full'>
                        <ResponsiveContainer width="100%" height="100%">
                            <BarChart data={data.symbolStats}>
                                <CartesianGrid strokeDasharray="3 3" opacity={0.1} vertical={false} />
                                <XAxis
                                    dataKey="name"
                                    stroke="#888888"
                                    fontSize={12}
                                    tickLine={false}
                                    axisLine={false}
                                />
                                <YAxis
                                    stroke="#888888"
                                    fontSize={12}
                                    tickLine={false}
                                    axisLine={false}
                                />
                                <Tooltip
                                    cursor={{ fill: 'hsl(var(--primary) / 0.1)' }}
                                    contentStyle={{ backgroundColor: 'hsl(var(--card))', borderColor: 'hsl(var(--border))', borderRadius: '8px' }}
                                    itemStyle={{ color: 'hsl(var(--foreground))' }}
                                />
                                <Bar
                                    dataKey="value"
                                    fill="hsl(var(--primary))"
                                    radius={[4, 4, 0, 0]}
                                />
                            </BarChart>
                        </ResponsiveContainer>
                    </div>
                </CardContent>
            </Card>
        </div>
    )
}
