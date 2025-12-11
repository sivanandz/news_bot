const pkg = require('yahoo-finance2');

console.log('Type of package:', typeof pkg);
console.log('Keys:', Object.keys(pkg));
if (pkg.default) {
    console.log('Type of default:', typeof pkg.default);
    console.log('Keys of default:', Object.keys(pkg.default));
}

async function run() {
    let yf;

    // Attempt 1: Default export as instance (v2 style)
    if (pkg.default && typeof pkg.default.quote === 'function') {
        console.log('Using default export as instance');
        yf = pkg.default;
    }
    // Attempt 2: Default export as Class (v3 style maybe?)
    else if (pkg.default && typeof pkg.default === 'function') {
        console.log('Instantiating default export');
        try {
            yf = new pkg.default();
        } catch (e) { console.log('Instantiation failed:', e.message); }
    }

    // Attempt 3: yahooFinance export
    if (!yf && pkg.yahooFinance) {
        console.log('Using named yahooFinance export');
        yf = pkg.yahooFinance;
    }

    if (!yf) {
        console.log('Could not find working instance. Trying to instantiate "YahooFinance" named export if exists');
        if (pkg.YahooFinance) {
            yf = new pkg.YahooFinance();
        }
    }

    if (yf) {
        try {
            console.log('Testing quote...');
            const q = await yf.quote('^NSEI');
            console.log('Success! Price:', q.regularMarketPrice);
        } catch (e) {
            console.error('Quote failed:', e.message);
        }
    } else {
        console.error('Failed to initialize library');
    }
}

run();
