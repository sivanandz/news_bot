const yfPackage = require('yahoo-finance2');

async function test() {
    console.log("Package Exports Keys:", Object.keys(yfPackage));

    // Try to find the correct instance
    let yf = yfPackage.default;

    // If it's a class or not usable directly as instance, try to instantiate or find named export
    if (typeof yf === 'function' && !yf.quote) {
        console.log("'default' export seems to be a Class or Function. Instantiating...");
        try {
            yf = new yf();
        } catch (e) {
            console.log("Could not instantiate 'default'. Trying named 'yahooFinance'...");
            if (yfPackage.yahooFinance) {
                yf = yfPackage.yahooFinance;
            }
        }
    }

    if (!yf || !yf.quote) {
        console.log("Still no working 'quote' method. trying 'YahooFinance' class export...");
        if (yfPackage.YahooFinance) {
            yf = new yfPackage.YahooFinance();
        }
    }

    try {
        console.log("Testing NIFTY 50 (^NSEI)...");
        const quote = await yf.quote('^NSEI');
        console.log("Quote OK:", quote.regularMarketPrice);
        console.log("NIFTY 50 Test Passed!");
    } catch (e) {
        console.error("Error:", e.message);
        console.error("Full Error:", e);
    }
}

test();
