const pkg = require('yahoo-finance2');
const util = require('util');

console.log('--- DIAGNOSTIC START ---');
console.log('Package Keys:', Object.keys(pkg));
if (pkg.default) console.log('pkg.default type:', typeof pkg.default);

async function run() {
    try {
        let YFClass = pkg.YahooFinance || pkg.default;

        // If neither, maybe pkg itself is the class/function?
        if (!YFClass && typeof pkg === 'function') YFClass = pkg;
        // As a last resort, maybe it's the instance itself (v2 style singleton)?
        if (!YFClass && typeof pkg === 'object') YFClass = pkg;

        if (!YFClass) {
            console.error('CRITICAL: Could not find YahooFinance Class or Instance');
            return;
        }

        console.log('Resolving YF instance...');
        let yf;
        // Check if YFClass is a constructor (function)
        if (typeof YFClass === 'function') {
            try {
                // Try to instantiate
                yf = new YFClass();
                console.log('Successfully instantiated via new YFClass()');
            } catch (e) {
                // If instantiation failed (e.g. "is not a constructor"), maybe it's just a function or the instance itself?
                console.log('Instantiation failed (' + e.message + '), treating as instance/singleton');
                yf = YFClass;
            }
        } else {
            // It's an object, assume instance
            console.log('YFClass is an object, using as instance');
            yf = YFClass;
        }

        if (!yf || typeof yf.quote !== 'function') {
            console.error('CRITICAL: Resolved object does not have .quote method. Dump:', util.inspect(yf));
            // One last try: pkg.default might be the instance if we missed it
            if (pkg.default && typeof pkg.default.quote === 'function') {
                console.log('Found .quote on pkg.default, using that.');
                yf = pkg.default;
            }
        }

        if (!yf || typeof yf.quote !== 'function') {
            console.error('FATAL: Could not initialize usable YahooFinance instance.');
            return;
        }

        console.log('--- FETCHING DATA ---');
        console.log('Fetching NIFTY 50 Quote (^NSEI)...');
        const quote = await yf.quote('^NSEI');
        console.log('SUCCESS: NIFTY Price:', quote.regularMarketPrice);

        console.log('Fetching NIFTY History (1d interval, Dec 2025)...');
        // Note: Using a past date for period1 to ensure data exists. 
        // Using 2024-12-01 to be safe (1 year ago from user's "current" 2025 date? Or just recent if 2025 is real).
        // User metadata says 2025-12-09. So 2025-12-01 is 8 days ago.
        const history = await yf.historical('^NSEI', {
            period1: '2025-12-01',
            interval: '1d'
        });
        console.log('SUCCESS: History Rows:', history.length);
        if (history.length > 0) {
            console.log('Last Candle:', history[history.length - 1]);
        }

        console.log('--- DIAGNOSTIC COMPLETE ---');
    } catch (e) {
        console.error('--- FAILURE ---');
        console.error(e);
    }
}

run();
