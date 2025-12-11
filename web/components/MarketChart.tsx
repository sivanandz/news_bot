"use client"

import { useEffect, useRef, useState } from 'react';

interface MarketChartProps {
    symbol: 'NIFTY' | 'SENSEX';
    interval: 'D' | '60' | '15';
}

export function MarketChart({ symbol, interval }: MarketChartProps) {
    const chartContainerRef = useRef<HTMLDivElement>(null);
    const chartRef = useRef<any>(null);
    const seriesRef = useRef<any>(null);
    const [loading, setLoading] = useState(true);
    const [error, setError] = useState<string | null>(null);
    const [marketData, setMarketData] = useState<any>(null);
    const [chartReady, setChartReady] = useState(false);

    // Fetch Data
    useEffect(() => {
        let isMounted = true;

        const fetchData = async () => {
            if (isMounted) {
                setLoading(true);
                setError(null);
            }

            try {
                const res = await fetch(`/api/market?symbol=${symbol}&interval=${interval}`);

                // Try to parse JSON even if response is not ok to get error details
                let json;
                try {
                    json = await res.json();
                } catch (parseError) {
                    throw new Error(`Network error: ${res.status} ${res.statusText}`);
                }

                if (!res.ok) {
                    throw new Error(json.error || json.details || `Server error: ${res.status}`);
                }

                if (isMounted) {
                    setMarketData(json);
                    setLoading(false);
                }
            } catch (err: any) {
                if (isMounted) {
                    console.error("Market Data Error:", err);
                    const errorMessage = err.message || 'Unable to load chart data';
                    setError(errorMessage);
                    setLoading(false);
                }
            }
        };

        fetchData();

        // Auto-refresh every minute
        const timer = setInterval(fetchData, 60000);
        return () => {
            isMounted = false;
            clearInterval(timer);
        };
    }, [symbol, interval]);

    // Initialize/Update Chart with dynamic import
    useEffect(() => {
        if (!chartContainerRef.current || loading || error || !marketData) return;

        let isMounted = true;
        let chart: any = null;
        let resizeHandler: (() => void) | null = null;

        const initChart = async () => {
            try {
                // Dynamically import lightweight-charts with correct v5 exports
                const { createChart, ColorType, CandlestickSeries } = await import('lightweight-charts');

                if (!isMounted || !chartContainerRef.current) return;

                // Cleanup previous chart if it exists
                if (chartRef.current) {
                    try {
                        chartRef.current.remove();
                    } catch (e) {
                        // Chart already disposed, ignore
                    }
                    chartRef.current = null;
                    seriesRef.current = null;
                }

                chart = createChart(chartContainerRef.current, {
                    layout: {
                        background: { type: ColorType.Solid, color: 'transparent' },
                        textColor: '#d1d5db',
                    },
                    grid: {
                        vertLines: { color: 'rgba(42, 46, 57, 0.5)' },
                        horzLines: { color: 'rgba(42, 46, 57, 0.5)' },
                    },
                    width: chartContainerRef.current.clientWidth,
                    height: 400,
                    timeScale: {
                        timeVisible: true,
                        secondsVisible: false,
                        borderColor: '#4b5563',
                    },
                    rightPriceScale: {
                        borderColor: '#4b5563',
                    },
                });

                if (!isMounted) {
                    chart.remove();
                    return;
                }

                // Use correct v5 API: addSeries(SeriesType, options)  
                const candlestickSeries = chart.addSeries(CandlestickSeries, {
                    upColor: '#22c55e',
                    downColor: '#ef4444',
                    borderVisible: false,
                    wickUpColor: '#22c55e',
                    wickDownColor: '#ef4444',
                });

                if (marketData.data && marketData.data.length > 0) {
                    // Sort and deduplicate data
                    const sortedData = [...marketData.data].sort((a: any, b: any) => a.time - b.time);
                    const uniqueData = sortedData.filter((item, index, self) =>
                        index === self.findIndex((t) => t.time === item.time)
                    );

                    if (isMounted) {
                        candlestickSeries.setData(uniqueData);
                        chart.timeScale().fitContent();
                    }
                }

                if (!isMounted) {
                    chart.remove();
                    return;
                }

                chartRef.current = chart;
                seriesRef.current = candlestickSeries;

                resizeHandler = () => {
                    if (chartRef.current && chartContainerRef.current) {
                        try {
                            chartRef.current.applyOptions({ width: chartContainerRef.current.clientWidth });
                        } catch (e) {
                            // Chart disposed, ignore
                        }
                    }
                };

                window.addEventListener('resize', resizeHandler);

                if (isMounted) {
                    setChartReady(true);
                }
            } catch (err) {
                console.error("Chart initialization error:", err);
                if (isMounted) {
                    setError("Failed to initialize chart");
                }
            }
        };

        initChart();

        return () => {
            isMounted = false;
            setChartReady(false);

            if (resizeHandler) {
                window.removeEventListener('resize', resizeHandler);
            }

            if (chartRef.current) {
                try {
                    chartRef.current.remove();
                } catch (e) {
                    // Chart already disposed, ignore
                }
                chartRef.current = null;
            }

            seriesRef.current = null;
        };
    }, [marketData, loading, error]);

    return (
        <div className="relative w-full h-[400px]">
            {loading && (
                <div className="absolute inset-0 flex items-center justify-center bg-card/50 backdrop-blur-sm z-10 transition-all">
                    <div className="flex flex-col items-center gap-3">
                        <div className="w-8 h-8 border-4 border-primary border-t-transparent rounded-full animate-spin"></div>
                        <span className="text-sm text-muted-foreground animate-pulse">Loading market data...</span>
                    </div>
                </div>
            )}

            {error && (
                <div className="absolute inset-0 flex items-center justify-center z-10">
                    <div className="text-destructive bg-destructive/10 px-4 py-2 rounded-lg border border-destructive/20 text-center max-w-[80%]">
                        <p className="font-semibold text-sm">Failed to load chart</p>
                        <p className="text-xs opacity-80 mt-1">{error}</p>
                    </div>
                </div>
            )}

            {!loading && !error && marketData?.meta && chartReady && (
                <div className="absolute top-2 left-2 z-10 bg-card/80 backdrop-blur px-3 py-1.5 rounded-lg border border-border shadow-sm pointer-events-none">
                    <div className="flex items-baseline gap-2">
                        <span className="text-xl font-bold">
                            {marketData.meta.price?.toLocaleString('en-IN', { style: 'currency', currency: 'INR' })}
                        </span>
                        <span className={`text-sm font-medium ${marketData.meta.change >= 0 ? 'text-green-500' : 'text-red-500'}`}>
                            {marketData.meta.change > 0 ? '+' : ''}{marketData.meta.change?.toFixed(2)} ({marketData.meta.changePercent?.toFixed(2)}%)
                        </span>
                    </div>
                    <div className="text-[10px] text-muted-foreground">
                        Provided by Yahoo Finance • Delayed 15m
                    </div>
                </div>
            )}

            <div ref={chartContainerRef} className="w-full h-full" />
        </div>
    );
}
