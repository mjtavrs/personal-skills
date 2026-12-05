import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import assert from 'node:assert/strict';
import { execFileSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { plan, apply, doctor } from './installer.mjs';
import { audit } from './migration.mjs';

const source=fileURLToPath(new URL('../../',import.meta.url));
const ref=execFileSync('git',['-C',source,'rev-parse','HEAD'],{encoding:'utf8'}).trim();
const project=fs.mkdtempSync(path.join(os.tmpdir(),'pskills-real-'));
try{
  fs.writeFileSync(path.join(project,'AGENTS.md'),'# Consumer-specific rules\n');
  const opts={source,ref,project,action:'init',target:'codex',profile:'full'};
  const p=plan(opts);
  assert.equal(p.conflicts.length,0);
  assert.deepEqual(fs.readdirSync(project),['AGENTS.md']);
  apply(opts);
  const d=doctor(project);
  assert.equal(d.status,'ok');
  assert.equal(d.manualAgentsMerge,true);
  assert.equal(fs.readFileSync(path.join(project,'AGENTS.md'),'utf8'),'# Consumer-specific rules\n');
  const lock=JSON.parse(fs.readFileSync(path.join(project,'pskills.lock.json')));
  assert.equal(Object.keys(lock.files).filter(p=>p.startsWith('.agents/skills/')).length,18);
  assert.equal(Object.keys(lock.files).filter(p=>p.startsWith('.codex/agents/')).length,6);
  const a=audit(project,project,{});
  assert.equal(a.skills.filter(s=>s.managed).length,18);
  assert.equal(a.migrationCandidates.length,0);
  assert.equal(plan({...opts,action:'update'}).changes.length,0);
  console.log(JSON.stringify({status:'pass',platform:process.platform,ref,managedFiles:Object.keys(lock.files).length,runtimeVerified:false}));
}finally{fs.rmSync(project,{recursive:true,force:true})}
