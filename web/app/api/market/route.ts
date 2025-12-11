import { NextResponse } from 'next/server';
import * as yahooFinanceModule from 'yahoo-finance2';

// Robust instantiation to handle ESM/CJS interop in Next.js
let yahooFinance: any;

try {
    const pkg: any = yahooFinanceModule;
    // If pkg.default is the class constructor (common in CJS import of default export)
    if (pkg.default && typeof pkg.default === 'function') {
        yahooFinance = new pkg.default();
    }
    // If pkg itself is the class constructor
    else if (typeof pkg === 'function') {
        yahooFinance = new pkg();
    }
    // If pkg.YahooFinance is the named export class
    else if (pkg.YahooFinance && typeof pkg.YahooFinance === 'function') {
        yahooFinance = new pkg.YahooFinance();
    }
    // Fallback: maybe it's already instantiated (v2 style or weird interop)
    else {
        yahooFinance = pkg.default || pkg;
    }
} catch (e) {
    console.error("Critical: Failed to instantiate YahooFinance:", e);
}

export async function GET(request: Request) {
    const { searchParams } = new URL(request.url);
    const symbol = searchParams.get('symbol');
    const interval = searchParams.get('interval');

    if (!yahooFinance) {
        return NextResponse.json({ error: 'Server Error: Yahoo Finance library failed to initialize' }, { status: 500 });
    }

    if (!symbol || !interval) {
        return NextResponse.json({ error: 'Missing symbol or interval' }, { status: 400 });
    }

    // Map internal symbols to Yahoo Finance symbols
    const symbolMap: Record<string, string> = {
        'NIFTY': '^NSEI',
        'SENSEX': '^BSESN',
    };

    const yfSymbol = symbolMap[symbol] || symbol;

    // Map internal intervals to Yahoo Finance intervals
    // Yahoo Finance requires specific formats for intraday: 1m, 2m, 5m, 15m, 30m, 60m, 90m (not 1h)
    const intervalMap: Record<string, string> = {
        'D': '1d',
        '60': '60m',  // Use 60m instead of 1h for hourly
        '15': '15m'
    };

    const yfInterval = intervalMap[interval] as "1d" | "60m" | "15m" | undefined;

    if (!yfInterval) {
        return NextResponse.json({ error: 'Invalid interval' }, { status: 400 });
    }

    try {
        // Determine range based on interval
        // 1d -> 1y, 60m -> 1mo, 15m -> 5d (Yahoo limits intraday data)
        let range: "1y" | "1mo" | "5d" = "1mo";
        if (yfInterval === '1d') range = '1y';
        if (yfInterval === '60m') range = '1mo';
        if (yfInterval === '15m') range = '5d';

        // Calculate start date
        const endDate = new Date();
        const startDate = new Date();

        if (range === '1y') startDate.setFullYear(endDate.getFullYear() - 1);
        else if (range === '1mo') startDate.setMonth(endDate.getMonth() - 1);
        else if (range === '5d') startDate.setDate(endDate.getDate() - 7);

        let quotes: any[];

        // Use different methods for daily vs intraday data
        if (yfInterval === '1d') {
            // Daily data uses historical() method
            const query = {
                period1: startDate,
                period2: endDate,
                interval: yfInterval
            };
            quotes = await yahooFinance.historical(yfSymbol, query);
        } else {
            // Intraday data (60m, 15m) uses chart() method
            const chartResult = await yahooFinance.chart(yfSymbol, {
                period1: startDate,
                period2: endDate,
                interval: yfInterval
            });

            // Extract quotes from chart result
            quotes = chartResult.quotes || [];
        }

        // Format for Lightweight Charts
        const chartData = quotes.map((q: any) => ({
            time: Math.floor(new Date(q.date).getTime() / 1000) + (19800), // Adjust for timeframe if needed
            open: q.open,
            high: q.high,
            low: q.low,
            close: q.close,
        })).filter((q: any) => q.open !== null);

        // Get current live quote
        const quote = await yahooFinance.quote(yfSymbol);

        return NextResponse.json({
            data: chartData,
            meta: {
                symbol: symbol,
                price: quote.regularMarketPrice,
                change: quote.regularMarketChange,
                changePercent: quote.regularMarketChangePercent,
                currency: quote.currency
            }
        });

    } catch (error: any) {
        console.error('Yahoo Finance Error:', error);
        return NextResponse.json({ error: 'Failed to fetch data', details: error.message }, { status: 500 });
    }
}
