const yahooFinance = require('yahoo-finance2').default;

async function test() {
    try {
        console.log("Testing NIFTY 50 (^NSEI)...");
        const quote = await yahooFinance.quote('^NSEI');
        console.log("Quote OK:", quote.regularMarketPrice);

        console.log("Testing Historical Data (1d)...");
        const result = await yahooFinance.historical('^NSEI', {
            period1: '2024-01-01',
            interval: '1d'
        });
        console.log("Historical OK, Rows:", result.length);

        console.log("NIFTY 50 Test Passed!");
    } catch (e) {
        console.error("NIFTY 50 Error:", e.message);
    }
}

test();
