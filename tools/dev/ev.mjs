// Evaluate a script file in my live LOTUSWILD page and print the JSON result.
import puppeteer from 'puppeteer-core'; import fs from 'fs';
const b = await puppeteer.connect({ browserURL: 'http://127.0.0.1:9477', defaultViewport: null }); const pg = (await b.pages()).find(p => p.url().includes('5847')); if (!pg || !(await pg.title()).includes('LOTUSWILD')) { console.log('not the LOTUSWILD window'); process.exit(1); }
await pg.waitForFunction(() => window.lw?.ready, { timeout: 85000, polling: 300 }); const r = await pg.evaluate(fs.readFileSync(process.argv[2], 'utf8')); console.log(typeof r === 'string' ? r : JSON.stringify(r)); b.disconnect();
