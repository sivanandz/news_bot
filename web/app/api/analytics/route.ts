import { NextResponse } from 'next/server'
import sqlite3 from 'sqlite3'
import { open } from 'sqlite'
import path from 'path'

// Database path - same as news route
const DB_PATH = path.join(process.cwd(), '..', 'news_bot.db')

async function getDatabase() {
    return open({
        filename: DB_PATH,
        driver: sqlite3.Database
    })
}

export async function GET() {
    try {
        const db = await getDatabase()

        // 1. Sentiment Trend (Last 7 Days)
        const sentimentTrend = await db.all(`
            SELECT 
                date(published_date) as date,
                AVG(sentiment_score) as avg_sentiment,
                COUNT(*) as count
            FROM news_items
            WHERE published_date >= date('now', '-7 days')
            GROUP BY date(published_date)
            ORDER BY date(published_date) ASC
        `)

        // 2. Statistics by Source (Top 5)
        const sourceStats = await db.all(`
            SELECT 
                source as name,
                COUNT(*) as value,
                AVG(sentiment_score) as avg_sentiment
            FROM news_items
            GROUP BY source
            ORDER BY value DESC
            LIMIT 5
        `)

        // 3. Sentiment Distribution
        const sentimentDist = await db.get(`
            SELECT 
                SUM(CASE WHEN sentiment_label = 'POSITIVE' THEN 1 ELSE 0 END) as positive,
                SUM(CASE WHEN sentiment_label = 'NEGATIVE' THEN 1 ELSE 0 END) as negative,
                SUM(CASE WHEN sentiment_label = 'NEUTRAL' THEN 1 ELSE 0 END) as neutral
            FROM news_items
        `)

        // 4. Top Mentioned Symbols (Needs JS processing since symbols are comma-separated strings)
        // Fetching recent 500 items to analyze symbols
        const recentItems = await db.all(`
            SELECT symbols, sentiment_score 
            FROM news_items 
            WHERE symbols IS NOT NULL AND symbols != ''
            ORDER BY published_date DESC 
            LIMIT 500
        `)

        const symbolMap = new Map<string, { count: number, totalSentiment: number }>()

        recentItems.forEach((item: any) => {
            const symbols = item.symbols.split(',').map((s: string) => s.trim()).filter((s: string) => s)
            symbols.forEach((sym: string) => {
                const current = symbolMap.get(sym) || { count: 0, totalSentiment: 0 }
                symbolMap.set(sym, {
                    count: current.count + 1,
                    totalSentiment: current.totalSentiment + item.sentiment_score
                })
            })
        })

        const symbolStats = Array.from(symbolMap.entries())
            .map(([name, stats]) => ({
                name,
                value: stats.count,
                sentiment: stats.totalSentiment / stats.count
            }))
            .sort((a, b) => b.value - a.value)
            .slice(0, 10)

        await db.close()

        return NextResponse.json({
            sentimentTrend,
            sourceStats,
            sentimentDist: [
                { name: 'Positive', value: sentimentDist?.positive || 0, color: '#4ade80' },
                { name: 'Neutral', value: sentimentDist?.neutral || 0, color: '#facc15' },
                { name: 'Negative', value: sentimentDist?.negative || 0, color: '#f87171' }
            ],
            symbolStats
        })

    } catch (error) {
        console.error('Analytics API Error:', error)
        return NextResponse.json({ error: 'Failed to fetch analytics' }, { status: 500 })
    }
}
