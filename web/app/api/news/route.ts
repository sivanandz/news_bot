import { NextResponse } from 'next/server'
import sqlite3 from 'sqlite3'
import { open } from 'sqlite'
import path from 'path'

// Database path - adjust to point to parent directory's news_bot.db
const DB_PATH = path.join(process.cwd(), '..', 'news_bot.db')

async function getDatabase() {
    const db = await open({
        filename: DB_PATH,
        driver: sqlite3.Database
    })
    return db
}

export async function GET() {
    try {
        const db = await getDatabase()

        // Fetch recent news
        const news = await db.all(`
      SELECT * FROM news_items 
      ORDER BY published_date DESC 
      LIMIT 1000
    `)

        // Convert symbols from comma-separated string to array
        const formattedNews = news.map((item: any) => ({
            ...item,
            symbols: typeof item.symbols === 'string' ? item.symbols.split(',').filter((s: string) => s.trim()) : []
        }))

        // Get statistics
        const stats = await db.get(`
      SELECT 
        COUNT(*) as total,
        SUM(CASE WHEN sentiment_label = 'POSITIVE' THEN 1 ELSE 0 END) as positive,
        SUM(CASE WHEN sentiment_label = 'NEGATIVE' THEN 1 ELSE 0 END) as negative,
        SUM(CASE WHEN sentiment_label = 'NEUTRAL' THEN 1 ELSE 0 END) as neutral
      FROM news_items
    `)

        await db.close()

        return NextResponse.json({
            news: formattedNews,
            stats: stats || { total: 0, positive: 0, negative: 0, neutral: 0 }
        })

    } catch (error) {
        console.error('Database error:', error)
        return NextResponse.json({
            news: [],
            stats: { total: 0, positive: 0, negative: 0, neutral: 0 },
            error: 'Failed to fetch news'
        }, { status: 500 })
    }
}
