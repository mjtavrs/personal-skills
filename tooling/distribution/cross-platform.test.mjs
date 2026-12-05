import fs from 'node:fs';
import os from 'node:os';
import path from 'node:path';
import { test } from 'node:test';
import assert from 'node:assert/strict';
import { execFileSync, spawnSync } from 'node:child_process';
import { fileURLToPath } from 'node:url';
import { plan, apply, doctor } from './installer.mjs';
import { audit, environment } from './migration.mjs';

const catalog=JSON.parse(fs.readFileSync(new URL('./catalog.json',import.meta.url)));
const cli=fileURLToPath(new URL('./cli.mjs',import.meta.url));
function fixture(t){
  const root=fs.mkdtempSync(path.join(os.tmpdir(),'pskills-cross-'));
  t.after(()=>fs.rmSync(root,{recursive:true,force:true}));
  const source=path.join(root,'source'),project=path.join(root,'project'),home=path.join(root,'home');
  for(const p of [source,project,home])fs.mkdirSync(p);
  const git=(...args)=>execFileSync('git',['-C',source,...args],{encoding:'utf8',stdio:['ignore','pipe','pipe']}).trim();
  const put=(root,rel,body)=>{const p=path.join(root,rel);fs.mkdirSync(path.dirname(p),{recursive:true});fs.writeFileSync(p,body)};
  git('init','-q');git('config','user.name','Fixture');git('config','user.email','fixture@example.invalid');git('config','core.autocrlf','false');
  for(const m of Object.values(catalog.modules))for(const f of m.files){
    put(source,f.from,'fixture '+f.from+'\n');
    if(f.to.startsWith('.codex/agents/'))put(source,'agents/claude/'+path.basename(f.to,'.toml')+'.md','fixture Claude '+f.from+'\n');
  }
  put(source,'tooling/distribution/catalog.json',JSON.stringify(catalog));
  git('add','.');git('commit','-qm','fixture');
  return {root,source,project,home,put,opts:{action:'init',source,project,ref:git('rev-parse','HEAD')}};
}
const exists=(f,rel)=>fs.existsSync(path.join(f.project,rel));
const lock=f=>JSON.parse(fs.readFileSync(path.join(f.project,'pskills.lock.json')));
const skill=name=>'---\nname: '+name+'\ndescription: Test\n---\n\nTest.\n';

test('Claude profile full installs only Claude native files and imports AGENTS',t=>{
  const f=fixture(t);apply({...f.opts,target:'claude',profile:'full'});
  assert.equal(lock(f).target,'claude');
  assert.equal(Object.keys(lock(f).files).filter(p=>p.startsWith('.claude/skills/')).length,18);
  assert.equal(Object.keys(lock(f).files).filter(p=>p.startsWith('.claude/agents/')).length,6);
  assert.equal(exists(f,'.codex'),false);assert.equal(exists(f,'.agents'),false);
  assert.match(fs.readFileSync(path.join(f.project,'CLAUDE.md'),'utf8'),/@AGENTS\.md/);
  assert.equal(doctor(f.project).manualClaudeMerge,false);
});
test('both installs both runtimes and preserves local instructions',t=>{
  const f=fixture(t);f.put(f.project,'AGENTS.md','local project');f.put(f.project,'CLAUDE.md','local Claude');
  f.put(f.project,'.claude/settings.json','{}');
  const p=apply({...f.opts,target:'both'});
  assert.equal(p.manualAgentsMerge,true);assert.equal(p.manualClaudeMerge,true);
  assert.equal(fs.readFileSync(path.join(f.project,'CLAUDE.md'),'utf8'),'local Claude');
  assert.equal(fs.readFileSync(path.join(f.project,'.claude/settings.json'),'utf8'),'{}');
  assert.ok(exists(f,'.agents/skills/code-review/SKILL.md'));assert.ok(exists(f,'.claude/skills/code-review/SKILL.md'));
});
test('existing M9 Codex lock can expand to both; runtime removal is blocked',t=>{
  const f=fixture(t);apply(f.opts);
  const opts={...f.opts,action:'update',target:'both'};
  assert.equal(plan(opts).conflicts.length,0);apply(opts);
  assert.equal(lock(f).target,'both');assert.equal(doctor(f.project).status,'ok');
  assert.throws(()=>plan({...opts,target:'claude'}),/removal/);
  apply({...f.opts,action:'install',workflow:['backend']});
  assert.ok(exists(f,'.claude/skills/domain-data-modeler/SKILL.md'));
});
test('Claude unmanaged collision blocks all writes',t=>{
  const f=fixture(t);f.put(f.project,'.claude/skills/code-review/SKILL.md','local');
  assert.throws(()=>apply({...f.opts,target:'claude'}),/Conflicts/);
  assert.equal(exists(f,'pskills.lock.json'),false);
});
test('audit detects legacy and duplicate names, does not rewrite anything',t=>{
  const f=fixture(t);f.put(f.project,'.cursor/skills/component-split-enforcer/SKILL.md',skill('component-split-enforcer'));
  f.put(f.home,'.agents/skills/code-review/SKILL.md',skill('code-review'));
  f.put(f.project,'.claude/skills/code-review/SKILL.md',skill('code-review')+'local');
  f.put(f.project,'AGENTS.md','local rules');f.put(f.project,'.claude/settings.json','PRIVATE_SENTINEL');
  const a=audit(f.project,f.home,{});
  assert.equal(a.readOnly,true);assert.equal(a.legacy[0].replacements[0],'clean-code-editor');
  assert.equal(a.duplicates[0].identical,false);
  assert.equal(a.instructions.find(i=>i.path==='AGENTS.md').linked,false);
  assert.equal(JSON.stringify(a).includes('PRIVATE_SENTINEL'),false);
  assert.equal(fs.readFileSync(path.join(f.project,'AGENTS.md'),'utf8'),'local rules');
});
test('audit skips linked skill directories',t=>{
  const f=fixture(t);f.put(f.home,'outside/SKILL.md',skill('private-skill'));
  fs.mkdirSync(path.join(f.project,'.agents/skills'),{recursive:true});
  fs.symlinkSync(path.join(f.home,'outside'),path.join(f.project,'.agents/skills/linked'),process.platform==='win32'?'junction':'dir');
  const a=audit(f.project,f.home,{});
  assert.equal(a.skills.length,0);assert.equal(a.issues.length,1);
});
test('environment does not invoke executables; migration rejects apply',t=>{
  const f=fixture(t);assert.equal(environment({PATH:''}).commands.claude,false);
  const r=spawnSync(process.execPath,[cli,'migrate','--project',f.project,'--apply'],{encoding:'utf8'});
  assert.equal(r.status,2);assert.match(r.stderr,/read-only/);
});
