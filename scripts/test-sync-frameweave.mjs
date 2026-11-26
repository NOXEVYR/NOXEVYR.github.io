import assert from 'node:assert/strict';
import {releaseDownloadUrl} from './sync-frameweave.mjs';

const url = 'https://github.com/NOXEVYR/frameweave/releases/download/v0.11.8/PrismCanvas-v0.11.8-Windows-x64.zip';
const release = {tag_name:'v0.11.8',html_url:'https://github.com/NOXEVYR/frameweave/releases/tag/v0.11.8',draft:false,prerelease:false,
  assets:[{name:'PrismCanvas-v0.11.8-Windows-x64.zip',state:'uploaded',size:12345,browser_download_url:url}]};
const before = structuredClone(release);
assert.equal(releaseDownloadUrl('frameweave',release,'0.11.8'),url);
for (const mutate of [r=>{r.assets=[];},r=>{r.assets={};},r=>{r.assets[0].state='new';},r=>{delete r.assets[0].state;},
  r=>{r.assets[0].size=0;},r=>{r.assets[0].size=-1;},r=>{r.assets[0].size=1.5;},r=>{delete r.assets[0].size;},
  r=>{r.assets[0].name='PrismCanvas-v0.11.7-Windows-x64.zip';},r=>{r.assets[0].name='PrismCanvas-v0.11.8-source.zip';},
  r=>{r.assets[0].browser_download_url=url.replace('NOXEVYR','unrelated');},
  r=>{r.assets[0].browser_download_url=url.replace('frameweave','another');},
  r=>{r.assets[0].browser_download_url=url.replace('download/v0.11.8','download/v0.11.7');},
  r=>{r.assets[0].browser_download_url=url+'?token=untrusted';},r=>{r.assets.push(structuredClone(r.assets[0]));},
  r=>{r.draft=true;},r=>{r.prerelease=true;},r=>{r.tag_name='v0.11.8-preview.1';}]) {
  const current=structuredClone(release); mutate(current);
  assert.equal(releaseDownloadUrl('frameweave',current,'0.11.8'),current.html_url);
}
assert.equal(releaseDownloadUrl('frameweave',release,'0.11.9'),release.html_url);
for (const id of ['yingxu','ai-hub','proxy-switch','codex-switcher','video-catch','classicdesk','env-anchor','codex-pet','michelle-pet','casecontrol','zhiqun','qingyu']) {
  assert.equal(releaseDownloadUrl(id,release,'0.11.8'),release.html_url,id);
}
assert.deepEqual(release,before,'selection never mutates release metadata');
console.log('PASS PrismCanvas exact stable uploaded Windows ZIP, official URL boundaries, release fallback and other-project isolation (33 cases)');
