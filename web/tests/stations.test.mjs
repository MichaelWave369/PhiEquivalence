import {test} from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import {stationExamples,stations,allowedFixture} from '../src/stations.mjs';
const j=JSON.parse(fs.readFileSync(new URL('../src/fixtures.json',import.meta.url)));
test('nine exact replay groups and unknown remains unknown',()=>{
 assert.equal(stations.length,9);
 for(let i=0;i<9;i++)assert.equal(stationExamples(j,i).length,3);
 assert.equal(stationExamples(j,8)[2].evidence.verification,'UNAVAILABLE');
});
test('known PEC only; modified or oversized bytes refused',()=>{
 const known=JSON.stringify(j.families[24].evidence.pec);
 assert.ok(allowedFixture(known+'\n',[known]));
 assert.ok(!allowedFixture(known.replace('authority','anything'),[known]));
 assert.ok(!allowedFixture(' '.repeat(263000),[known]));
});
