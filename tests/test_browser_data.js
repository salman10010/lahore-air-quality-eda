/* Run with Node.js: node tests/test_browser_data.js */
const assert = require('node:assert/strict');
const fs = require('node:fs');
const path = require('node:path');
const docs = path.join(__dirname, '..', 'docs');
const M = require(path.join(docs, 'analysis.js'));
const config = JSON.parse(fs.readFileSync(path.join(docs, 'config.json'), 'utf8'));
const data = [2024, 2025].flatMap(year => M.readCsv(fs.readFileSync(path.join(docs, `data-${year}.csv`), 'utf8')));
const d = config.defaults;
assert.equal(data.length, 17544);
assert.deepEqual(M.kpis(M.filter(data, d)), {records:17544,average_pm25:68.53,average_aqi:151.45,min_pm25:3.6,max_pm25:365.1,high_aqi_hours:8829});
const winter = M.filter(data, {...d, season:'Winter'});
assert.equal(winter.length, 4344);
assert.equal(M.kpis(winter).average_pm25, 109.44);
assert.equal(M.filter(data, {...d, bands:[]}).length, 0);
assert.equal(M.filter(data, {...d, start:'2024-01-01', end:'2024-01-01'}).length, 24);
assert.equal(M.correlation(data, 'wind_speed_10m', 'pm2_5').toFixed(2), '-0.37');
console.log('Browser data tests passed.');
