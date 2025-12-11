"use client"

import { Badge } from "@/components/ui/badge"
import { ExternalLink, LineChart } from "lucide-react"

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

export default function NewsCard({ news }: { news: NewsItem }) {
    const getSentimentClass = (label: string) => {
        switch (label) {
            case "POSITIVE":
                return "sentiment-positive"
            case "NEGATIVE":
                return "sentiment-negative"
            default:
                return "sentiment-neutral"
        }
    }

    const formatDate = (dateStr: string) => {
        const date = new Date(dateStr)
        return date.toLocaleTimeString('en-US', {
            hour: '2-digit',
            minute: '2-digit'
        })
    }

    const openTradingView = (e: React.MouseEvent, symbol: string) => {
        e.stopPropagation()
        // Allow multiple symbols? Just take the first valid one or the specific one clicked if we had per-symbol buttons.
        // For now, let's open the chart for the first symbol in the list if available.
        const targetSymbol = symbol || (news.symbols && news.symbols[0]) || "NSE:NIFTY"
        window.open(`https://in.tradingview.com/chart/?symbol=${targetSymbol}`, '_blank')
    }

    return (
        <div
            className="group relative flex flex-col h-full bg-card border-none shadow-[0_4px_20px_-4px_rgba(0,0,0,0.1)] dark:shadow-[0_4px_20px_-4px_rgba(0,0,0,0.5)] rounded-2xl p-6 transition-all duration-300 hover:-translate-y-1 hover:shadow-[0_8px_30px_-4px_rgba(0,0,0,0.15)] dark:hover:shadow-[0_8px_30px_-4px_rgba(0,0,0,0.7)] cursor-pointer overflow-hidden"
            onClick={() => window.open(news.link, '_blank')}
        >
            {/* Gradient glow based on sentiment opacity-10 */}
            <div className={`absolute inset-0 opacity-[0.03] dark:opacity-[0.05] transition-opacity group-hover:opacity-[0.08] ${news.sentiment_label === "POSITIVE" ? "bg-green-500" :
                    news.sentiment_label === "NEGATIVE" ? "bg-red-500" : "bg-yellow-500"
                }`}></div>

            <div className="relative flex flex-col h-full space-y-4">
                {/* Header */}
                <div className="flex items-start justify-between gap-4">
                    <Badge variant="outline" className={`shrink-0 ${getSentimentClass(news.sentiment_label)}`}>
                        {news.sentiment_label}
                    </Badge>
                    {/* TradingView Icon for primary symbol */}
                    {news.symbols && news.symbols.length > 0 && (
                        <button
                            onClick={(e) => openTradingView(e, news.symbols[0])}
                            className="p-1.5 rounded-full hover:bg-secondary text-muted-foreground hover:text-primary transition-colors"
                            title="Open TradingView Chart"
                        >
                            <LineChart className="w-4 h-4" />
                        </button>
                    )}
                </div>

                {/* Title */}
                <h3 className="text-lg font-bold text-foreground leading-snug group-hover:text-primary transition-colors line-clamp-3">
                    {news.title}
                </h3>

                {/* Content */}
                {news.content && (
                    <p className="text-sm text-muted-foreground line-clamp-3 flex-1">
                        {news.content}
                    </p>
                )}

                {/* Footer Section: Symbols & Meta */}
                <div className="pt-4 border-t border-border/40 mt-auto">
                    <div className="flex flex-wrap gap-2 mb-3">
                        {news.symbols && news.symbols.slice(0, 3).map((symbol, idx) => (
                            <Badge key={idx} variant="secondary" className="text-xs font-normal bg-secondary/50 hover:bg-secondary">
                                {symbol}
                            </Badge>
                        ))}
                    </div>

                    <div className="flex items-center justify-between text-xs text-muted-foreground">
                        <span className="font-medium flex items-center gap-1">
                            {news.source}
                            <ExternalLink className="w-3 h-3 opacity-0 group-hover:opacity-100 transition-opacity" />
                        </span>
                        <span>{formatDate(news.published_date)}</span>
                    </div>
                </div>
            </div>
        </div>
    )
}
