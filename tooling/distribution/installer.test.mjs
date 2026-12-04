import { test } from 'node:test';
import assert from 'node:assert/strict';
import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { plan, apply, doctor, LOCK } from './installer.mjs';
const catalog = JSON.parse(fs.readFileSync(new URL('./catalog.json',import.meta.url)));
const cli = fileURLToPath(new URL('./cli.mjs',import.meta.url));
function fixture(t) {
  const temp=fs.mkdtempSync(path.join(os.tmpdir(),'pskills-m9-'));
  t.after(()=>fs.rmSync(temp,{recursive:true,force:true}));
  const source=path.join(temp,'source'),project=path.join(temp,'project'); fs.mkdirSync(source);fs.mkdirSync(project);
  const git=(...args)=>execFileSync('git',['-C',source,...args],{encoding:'utf8',stdio:['ignore','pipe','pipe']}).trim();
  git('init','-q');git('config','user.email','fixture@example.invalid');git('config','user.name','Fixture');git('config','core.autocrlf','false');
  const put=(rel,bytes)=>{const p=path.join(source,rel);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,bytes);};
  const commit=()=>{git('add','.');git('commit','-qm','fixture');return git('rev-parse','HEAD');};
  for(const m of Object.values(catalog.modules))for(const f of m.files)put(f.from,'fixture '+f.from+'\n');
  put('tooling/distribution/catalog.json',JSON.stringify(catalog));
  const ref=commit();return {source,project,ref,put,commit,git,opts:{action:'init',source,project,ref}};
}
const read=(f,rel)=>fs.readFileSync(path.join(f.project,rel),'utf8');
const lock=f=>JSON.parse(read(f,LOCK));
test('dry-run makes no changes, init creates managed guide and root bootstrap',t=>{
  const f=fixture(t);assert.equal(plan(f.opts).conflicts.length,0);assert.deepEqual(fs.readdirSync(f.project),[]);
  apply(f.opts);assert.match(read(f,'AGENTS.md'),/\.pskills\/PROJECT-INSTRUCTIONS.md/);assert.equal(doctor(f.project).status,'ok');assert.deepEqual(lock(f).modules,['core']);
});
test('existing AGENTS and config preserved, install is additive at pinned ref',t=>{
  const f=fixture(t);fs.writeFileSync(path.join(f.project,'AGENTS.md'),'local rules');fs.mkdirSync(path.join(f.project,'.codex'));fs.writeFileSync(path.join(f.project,'.codex/config.toml'),'local config');
  assert.equal(apply(f.opts).manualAgentsMerge,true);apply({...f.opts,action:'install',workflow:['operational-autonomy']});
  assert.equal(read(f,'AGENTS.md'),'local rules');assert.equal(read(f,'.codex/config.toml'),'local config');assert.ok(lock(f).modules.includes('controlled-autonomy'));assert.ok(lock(f).modules.includes('intelligent-testing'));assert.equal(lock(f).ref,f.ref);
});
test('full profile installs all 18 skills and six roles from pinned bytes',t=>{
  const f=fixture(t);f.put('skills/code-review/SKILL.md','uncommitted content');apply({...f.opts,profile:'full'});
  const files=Object.keys(lock(f).files);assert.equal(files.filter(p=>p.startsWith('.agents/')).length,18);assert.equal(files.filter(p=>p.startsWith('.codex/')).length,6);assert.match(read(f,'.agents/skills/code-review/SKILL.md'),/^fixture/);
});
test('updates explicit commit, idempotent plan, local root edits persist',t=>{
  const f=fixture(t);apply(f.opts);fs.appendFileSync(path.join(f.project,'AGENTS.md'),'\nMy project');f.put('core/principles.md','new\n');const next=f.commit();const opts={...f.opts,action:'update',ref:next};assert.equal(plan(opts).changes.length,2);apply(opts);assert.equal(read(f,'.pskills/core/principles.md'),'new\n');assert.equal(lock(f).ref,next);assert.match(read(f,'AGENTS.md'),/My project/);assert.equal(plan(opts).changes.length,0);
});
test('local drift and missing files block entire update',t=>{
  const f=fixture(t);apply(f.opts);fs.appendFileSync(path.join(f.project,'.pskills/core/principles.md'),'local');fs.unlinkSync(path.join(f.project,'.pskills/core/quality-gates.md'));f.put('core/agent-policy.md','new\n');const ref=f.commit();const opts={...f.opts,action:'update',ref};assert.equal(plan(opts).conflicts.length,2);assert.throws(()=>apply(opts),/Conflicts/);assert.equal(lock(f).ref,f.ref);assert.equal(doctor(f.project).status,'blocked');assert.match(read(f,'.pskills/core/agent-policy.md'),/^fixture/);
});
test('unmanaged collision blocks even byte-identical and no files written',t=>{
  const f=fixture(t);const p=path.join(f.project,'.agents/skills/code-review');fs.mkdirSync(p,{recursive:true});fs.writeFileSync(path.join(p,'SKILL.md'),'fixture skills/code-review/SKILL.md\n');assert.equal(plan(f.opts).conflicts.length,1);assert.throws(()=>apply(f.opts),/Conflicts/);assert.equal(fs.existsSync(path.join(f.project,LOCK)),false);assert.equal(fs.existsSync(path.join(f.project,'.pskills')),false);
});
test('linked ancestor rejected without writing outside target',t=>{
  const f=fixture(t);const outside=path.join(path.dirname(f.project),'outside');fs.mkdirSync(outside);fs.symlinkSync(outside,path.join(f.project,'.pskills'),process.platform==='win32'?'junction':'dir');assert.throws(()=>apply(f.opts),/Conflicts/);assert.deepEqual(fs.readdirSync(outside),[]);
});
test('case aliases and malicious catalog targets rejected',t=>{
  const f=fixture(t);fs.mkdirSync(path.join(f.project,'.PSKILLS'));assert.throws(()=>apply(f.opts),/Conflicts/);const bad=structuredClone(catalog);bad.modules.core.files[0].to='../outside';f.put('tooling/distribution/catalog.json',JSON.stringify(bad));const ref=f.commit();assert.throws(()=>plan({...f.opts,ref}),/Invalid mapping/);
});
test('upstream removals block rather than delete',t=>{
  const f=fixture(t);apply(f.opts);const next=structuredClone(catalog);next.modules.core.files=next.modules.core.files.filter(x=>x.from!=='core/principles.md');f.put('tooling/distribution/catalog.json',JSON.stringify(next));const ref=f.commit();assert.throws(()=>apply({...f.opts,action:'update',ref}),/Upstream removed/);assert.match(read(f,'.pskills/core/principles.md'),/^fixture/);
});
test('lock path traversal and concurrent claim rejected',t=>{
  const f=fixture(t);fs.writeFileSync(path.join(f.project,'.pskills-install.claim'),'busy');assert.throws(()=>apply(f.opts),/EEXIST/);fs.unlinkSync(path.join(f.project,'.pskills-install.claim'));apply(f.opts);const l=lock(f);l.files['../outside']='a'.repeat(64);fs.writeFileSync(path.join(f.project,LOCK),JSON.stringify(l));assert.throws(()=>doctor(f.project),/Invalid lock path/);
});
test('unknown profile, missing exact revision and CLI exit codes',t=>{
  const f=fixture(t);assert.throws(()=>plan({...f.opts,profile:'nope'}),/Unknown profile/);assert.throws(()=>plan({...f.opts,ref:'main'}),/commit SHA/);const args=['init','--source',f.source,'--project',f.project,'--ref',f.ref,'--profile','web'];const run=(...a)=>spawnSync(process.execPath,[cli,...a],{encoding:'utf8'});assert.equal(JSON.parse(run(...args).stdout).status,'preview');assert.ok(JSON.parse(run(...args,'--diff').stdout).changes[0].textDiff.added.length);assert.equal(run(...args,'--apply').status,0);assert.equal(JSON.parse(run('doctor','--project',f.project).stdout).status,'ok');assert.equal(run(...args,'--apply').status,2);
});
