"use client"

import { useEffect, useState, useMemo } from "react"
import NewsCard from "@/components/NewsCard"
import { Button } from "@/components/ui/button";
import { MarketChart } from "@/components/MarketChart";
import { Switch } from "@/components/ui/switch";
import { Label } from "@/components/ui/label";

interface NewsItem {
  id: number
  title: string
  link: string
  published_date: string
  source: string
  content: string
  symbols: string[]
  sentiment_score: number
  sentiment_label: "POSITIVE" | "NEGATIVE" | "NEUTRAL"
  created_at: string
}

type FilterType = "ALL" | "POSITIVE" | "NEGATIVE" | "NEUTRAL"

export default function Home() {
  const [news, setNews] = useState<NewsItem[]>([])
  const [loading, setLoading] = useState(true)
  const [filter, setFilter] = useState<FilterType>("ALL")
  const [onlyNSE, setOnlyNSE] = useState(false)
  const [selectedIndex, setSelectedIndex] = useState<'NIFTY' | 'SENSEX'>('SENSEX')
  const [timeframe, setTimeframe] = useState<'D' | '60' | '15'>('D')
  const [selectedSymbol, setSelectedSymbol] = useState<string | null>(null)
  const [stats, setStats] = useState({
    total: 0,
    positive: 0,
    negative: 0,
    neutral: 0
  })

  useEffect(() => {
    fetchNews()
    const interval = setInterval(fetchNews, 30000)
    return () => clearInterval(interval)
  }, [])

  const fetchNews = async () => {
    try {
      const response = await fetch('/api/news')
      const data = await response.json()
      setNews(data.news || [])
      setStats(data.stats || { total: 0, positive: 0, negative: 0, neutral: 0 })
      setLoading(false)
    } catch (error) {
      console.error('Error fetching news:', error)
      setLoading(false)
    }
  }

  // Filter Logic
  const filteredNews = useMemo(() => {
    let filtered = news

    // Filter by sentiment
    if (filter !== "ALL") {
      filtered = filtered.filter(item => item.sentiment_label === filter)
    }

    // Filter by NSE source
    if (onlyNSE) {
      filtered = filtered.filter(item => item.source.startsWith("NSE"))
    }

    // Filter by symbol
    if (selectedSymbol) {
      filtered = filtered.filter(item =>
        item.symbols && item.symbols.includes(selectedSymbol)
      )
    }

    return filtered
  }, [news, filter, selectedSymbol])

  // Top Symbols Logic
  const topSymbols = useMemo(() => {
    const counts: Record<string, number> = {}
    news.forEach(item => {
      item.symbols?.forEach(sym => {
        counts[sym] = (counts[sym] || 0) + 1
      })
    })
    return Object.entries(counts)
      .sort((a, b) => b[1] - a[1])
      .slice(0, 5)
  }, [news])

  return (
    <div className="space-y-8 max-w-[1600px] mx-auto">
      {/* Page Header */}
      <div className="flex items-center justify-between">
        <div>
          <h2 className="text-3xl font-bold tracking-tight bg-clip-text text-transparent bg-gradient-to-r from-foreground to-foreground/70">
            Dashboard
          </h2>
          <p className="text-muted-foreground">Market sentiment & intelligence.</p>
        </div>
      </div>

      {/* Stats Cards / Filter Buttons */}
      <div className="grid grid-cols-1 sm:grid-cols-2 lg:grid-cols-4 gap-4">
        <button
          onClick={() => setFilter("ALL")}
          className={`dashboard-card text-left transition-all ${filter === "ALL" ? "ring-2 ring-primary border-transparent" : "hover:border-primary/50"}`}
        >
          <p className="text-sm font-medium text-muted-foreground">Total Articles</p>
          <div className="text-3xl font-bold mt-2 text-foreground">{stats.total}</div>
        </button>

        <button
          onClick={() => setFilter("POSITIVE")}
          className={`dashboard-card text-left transition-all ${filter === "POSITIVE" ? "ring-2 ring-green-500 border-transparent bg-green-500/5 dark:bg-green-500/10" : "hover:border-green-500/50"}`}
        >
          <p className="text-sm font-medium text-green-600 dark:text-green-400">Bullish</p>
          <div className="text-3xl font-bold mt-2 text-foreground">{stats.positive}</div>
        </button>

        <button
          onClick={() => setFilter("NEGATIVE")}
          className={`dashboard-card text-left transition-all ${filter === "NEGATIVE" ? "ring-2 ring-red-500 border-transparent bg-red-500/5 dark:bg-red-500/10" : "hover:border-red-500/50"}`}
        >
          <p className="text-sm font-medium text-red-600 dark:text-red-400">Bearish</p>
          <div className="text-3xl font-bold mt-2 text-foreground">{stats.negative}</div>
        </button>

        <button
          onClick={() => setFilter("NEUTRAL")}
          className={`dashboard-card text-left transition-all ${filter === "NEUTRAL" ? "ring-2 ring-yellow-500 border-transparent bg-yellow-500/5 dark:bg-yellow-500/10" : "hover:border-yellow-500/50"}`}
        >
          <p className="text-sm font-medium text-yellow-600 dark:text-yellow-400">Neutral</p>
          <div className="text-3xl font-bold mt-2 text-foreground">{stats.neutral}</div>
        </button>
      </div>

      {/* Main Grid: Charts & News */}
      <div className="grid grid-cols-1 xl:grid-cols-3 gap-8">

        {/* Left Column: Charts & Top Symbols */}
        <div className="space-y-6 xl:col-span-1 h-fit">
          {/* Market Index Chart */}
          <div className="dashboard-card p-0 overflow-hidden">
            <div className="p-4 border-b border-border space-y-3">
              <div className="flex items-center justify-between">
                <h3 className="font-semibold">Market Index</h3>
                <div className="flex gap-2 bg-secondary/50 rounded-lg p-1">
                  <button
                    onClick={() => setSelectedIndex('NIFTY')}
                    className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${selectedIndex === 'NIFTY'
                      ? 'bg-primary text-primary-foreground shadow-sm'
                      : 'text-muted-foreground hover:text-foreground'
                      }`}
                  >
                    NIFTY 50
                  </button>
                  <button
                    onClick={() => setSelectedIndex('SENSEX')}
                    className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all ${selectedIndex === 'SENSEX'
                      ? 'bg-primary text-primary-foreground shadow-sm'
                      : 'text-muted-foreground hover:text-foreground'
                      }`}
                  >
                    SENSEX
                  </button>
                </div>
              </div>

              {/* Timeframe controls */}
              <div className="flex gap-2 bg-secondary/50 rounded-lg p-1">
                <button
                  onClick={() => setTimeframe('D')}
                  className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all flex-1 ${timeframe === 'D'
                    ? 'bg-card text-foreground shadow-sm'
                    : 'text-muted-foreground hover:text-foreground'
                    }`}
                >
                  Daily
                </button>
                <button
                  onClick={() => setTimeframe('60')}
                  className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all flex-1 ${timeframe === '60'
                    ? 'bg-card text-foreground shadow-sm'
                    : 'text-muted-foreground hover:text-foreground'
                    }`}
                >
                  1 Hour
                </button>
                <button
                  onClick={() => setTimeframe('15')}
                  className={`px-3 py-1.5 text-xs font-medium rounded-md transition-all flex-1 ${timeframe === '15'
                    ? 'bg-card text-foreground shadow-sm'
                    : 'text-muted-foreground hover:text-foreground'
                    }`}
                >
                  15 Min
                </button>
              </div>
            </div>
            <div className="h-[400px] w-full bg-card/50">
              <MarketChart symbol={selectedIndex} interval={timeframe} />
            </div>
          </div>

          {/* Top Symbols */}
          <div className="dashboard-card p-6">
            <div className="flex items-center justify-between mb-4">
              <h3 className="font-semibold">Trending Symbols</h3>
              {selectedSymbol && (
                <button
                  onClick={() => setSelectedSymbol(null)}
                  className="text-xs text-muted-foreground hover:text-foreground transition-colors"
                >
                  Clear
                </button>
              )}
            </div>
            <div className="space-y-3">
              {topSymbols.length > 0 ? topSymbols.map(([symbol, count], idx) => (
                <div
                  key={symbol}
                  className={`flex items-center justify-between p-3 rounded-xl transition-colors cursor-pointer ${selectedSymbol === symbol
                    ? 'bg-primary/20 border border-primary'
                    : 'bg-secondary/50 hover:bg-secondary'
                    }`}
                  onClick={() => setSelectedSymbol(selectedSymbol === symbol ? null : symbol)}
                >
                  <div className="flex items-center gap-3">
                    <span className="text-sm font-mono text-muted-foreground">#{idx + 1}</span>
                    <span className="font-semibold">{symbol}</span>
                  </div>
                  <span className="text-sm text-primary font-medium">{count} mentions</span>
                </div>
              )) : (
                <p className="text-muted-foreground text-sm">No symbols detected.</p>
              )}
            </div>
          </div>
        </div>

        {/* Right Column: Bento News Grid */}
        <div className="xl:col-span-2 space-y-6">
          <div className="flex items-center justify-between flex-wrap gap-2">
            <h3 className="text-xl font-semibold">
              {selectedSymbol
                ? `${selectedSymbol} News`
                : filter === "ALL" ? "Latest News" : `${filter.charAt(0) + filter.slice(1).toLowerCase()} News`}
            </h3>
            <div className="flex items-center gap-4">
              <div className="flex items-center space-x-2 border-r border-border pr-4">
                <Switch id="nse-mode" checked={onlyNSE} onCheckedChange={setOnlyNSE} />
                <Label htmlFor="nse-mode" className="text-sm font-medium leading-none cursor-pointer">Only NSE</Label>
              </div>

              {selectedSymbol && (
                <span className="text-xs bg-primary/20 text-primary px-2 py-1 rounded-full border border-primary">
                  {selectedSymbol}
                </span>
              )}
              <span className="text-sm text-muted-foreground">{filteredNews.length} results</span>
            </div>
          </div>

          {loading ? (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-4">
              {[1, 2, 3, 4].map((i) => (
                <div key={i} className="h-48 bg-card/50 animate-pulse rounded-2xl"></div>
              ))}
            </div>
          ) : filteredNews.length === 0 ? (
            <div className="dashboard-card text-center py-20">
              <p className="text-muted-foreground">No news matches your filter.</p>
              <Button variant="link" onClick={() => setFilter("ALL")}>Clear Filter</Button>
            </div>
          ) : (
            <div className="grid grid-cols-1 md:grid-cols-2 gap-6 auto-rows-fr">
              {filteredNews.map((item) => (
                <NewsCard key={item.id} news={item} />
              ))}
            </div>
          )}
        </div>

      </div>
    </div>
  )
}
