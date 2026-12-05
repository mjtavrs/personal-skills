import fs from 'node:fs';
import path from 'node:path';
import os from 'node:os';
import { createHash } from 'node:crypto';

const legacy = new Map(Object.entries({
  'brainstorming-preflight':['brainstorm-preflight'],
  'component-split-enforcer':['clean-code-editor'],
  'componente-split-enforcer':['clean-code-editor'],
  'plain-language-explainer':['Learning Mode'],
  'resilience-performance-master':['resilience-engineering','performance-optimization'],
  'secure-compliance-reviewer':['privacy-compliance-review','secure-backend-review']
}));
const canonical=new Set(["brainstorm-preflight","planning-architect","clean-code-editor","systematic-debugging","code-review","test-impact-analysis","domain-data-modeler","secure-backend-review","privacy-compliance-review","resilience-engineering","performance-optimization","design-handoff","figma-to-code","ux-flow-critic","sandbox-management","exploratory-testing","visual-regression","task-contract"]);
const dirs=['.agents/skills','.cursor/skills','.codex/skills','.claude/skills'];
const hash=bytes=>createHash('sha256').update(bytes).digest('hex');
function stat(p){try{return fs.lstatSync(p)}catch(e){if(e.code==='ENOENT')return null;throw e}}
function regular(root,rel,directory=false){
  let p=root;const parts=rel.split('/');
  for(let i=0;i<parts.length;i++){
    p=path.join(p,parts[i]);const s=stat(p);
    if(!s)return null;
    if(s.isSymbolicLink()|| (i===parts.length-1&&!directory?!s.isFile():!s.isDirectory()))throw new Error('Linked or incompatible path');
  }
  return p;
}
function readSmall(p){if(fs.statSync(p).size>262144)throw new Error('File too large');return fs.readFileSync(p)}
export function audit(project,home=os.homedir(),env=process.env){
  const projectRoot=fs.realpathSync(project),homeRoot=fs.realpathSync(home);
  const skills=[],issues=[],instructions=[],seen=new Set();
  const locations=[...dirs.map(rel=>({root:projectRoot,rel,scope:'project'})),...dirs.map(rel=>({root:homeRoot,rel,scope:'user'}))];
  for(const [key,label] of [['CODEX_HOME','codex'],['CLAUDE_CONFIG_DIR','claude']]){
    if(!env[key])continue;
    if(!path.isAbsolute(env[key])||!stat(env[key])?.isDirectory()||stat(env[key]).isSymbolicLink()){issues.push({scope:'user',path:key,reason:'Custom home unavailable or linked'});continue}
    locations.push({root:fs.realpathSync(env[key]),rel:'skills',scope:'user:'+label});
  }
  let lock;
  try{const p=regular(projectRoot,'pskills.lock.json');if(p)lock=JSON.parse(readSmall(p))}catch(e){issues.push({scope:'project',path:'pskills.lock.json',reason:e.message})}
  for(const {root,rel,scope} of locations){
    try{
      const dir=regular(root,rel,true);if(!dir||seen.has(dir))continue;seen.add(dir);
      for(const entry of fs.readdirSync(dir,{withFileTypes:true})){
        const name=entry.name,relative=rel+'/'+name+'/SKILL.md';
        if(entry.isSymbolicLink()){issues.push({scope,path:relative,reason:'Linked skill directory not inspected'});continue}
        if(!entry.isDirectory())continue;
        try{
          const p=regular(root,relative);if(!p)continue;
          const bytes=readSmall(p),text=bytes.toString('utf8');
          const metadata=text.match(/^---\r?\n([\s\S]*?)\r?\n---(?:\r?\n|$)/)?.[1].match(/^name:\s*([a-z0-9-]+)\s*$/m)?.[1];
          if(!metadata)issues.push({scope,path:relative,reason:'Name not recognized; review manually'});
          const skill=metadata??name,digest=hash(bytes);
          skills.push({name:skill,folder:name,scope,path:p,sha256:digest,managed:scope==='project'&&lock?.files?.[relative]===digest,replacements:legacy.get(skill)??legacy.get(name)??[]});
        }catch(e){issues.push({scope,path:relative,reason:e.message})}
      }
    }catch(e){issues.push({scope,path:rel,reason:e.message})}
  }
  const groups=new Map();
  for(const s of skills){const key=s.name.toLowerCase();if(!groups.has(key))groups.set(key,[]);groups.get(key).push(s)}
  const duplicates=[...groups].filter(([,v])=>v.length>1).map(([name,items])=>({name,paths:items.map(x=>x.path),identical:new Set(items.map(x=>x.sha256)).size===1,allManaged:items.every(x=>x.managed),action:'Review actual discovery; retain one active version per runtime'}));
  for(const rel of ['AGENTS.md','CLAUDE.md','.codex/config.toml','.claude/settings.json','.cursor/rules']){
    try{
      const p=regular(projectRoot,rel,rel==='.cursor/rules');if(!p)continue;
      let linked=null;
      if(rel==='AGENTS.md'||rel==='CLAUDE.md'){const text=readSmall(p).toString('utf8');linked=rel==='AGENTS.md'?text.includes('.pskills/PROJECT-INSTRUCTIONS.md'):/^@AGENTS\.md\s*$/m.test(text)}
      instructions.push({path:rel,linked,action:'Preserve and reconcile manually'});
    }catch(e){issues.push({scope:'project',path:rel,reason:e.message})}
  }
  const migrationCandidates=skills.filter(s=>!s.managed&&canonical.has(s.name)).map(s=>({name:s.name,path:s.path,scope:s.scope,sha256:s.sha256,action:'Compare with reviewed canonical version; preserve customizations before moving outside discovery'}));
  return {status:'audit',readOnly:true,skills,duplicates,legacy:skills.filter(s=>s.replacements.length),migrationCandidates,instructions,issues,notes:['No files modified; back up and move obsolete skills outside discovery directories after review.','Audit covers listed directories, not plugin, enterprise or ancestor discovery. Duplicate native copies can be intentional.','Unmanaged canonical names are candidates, not proof of an outdated version.','No settings contents printed.']};
}
export function environment(env=process.env){
  const search=name=>{
    const extensions=process.platform==='win32'?['.exe','.cmd','.bat','']:[''];
    for(const dir of (env.PATH??env.Path??'').split(path.delimiter).filter(Boolean))for(const ext of extensions){
      const p=path.join(dir,name+ext);
      try{if(fs.statSync(p).isFile()){if(process.platform!=='win32')fs.accessSync(p,fs.constants.X_OK);return true}}catch{}
    }
    return false;
  };
  return {platform:process.platform,arch:process.arch,node:process.version,commands:Object.fromEntries(['git','npm','python','python3','codex','claude','docker'].map(name=>[name,search(name)])),runtimeVerified:false,notes:['PATH presence only; no executables invoked, version/login/permissions not verified.']};
}
