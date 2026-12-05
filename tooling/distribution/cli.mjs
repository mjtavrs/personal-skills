#!/usr/bin/env node
import { parseArgs } from 'node:util';
import { plan, apply, report, doctor } from './installer.mjs';
import { audit, environment } from './migration.mjs';
const help = `pskills — local, pinned project installer (M10)
  pskills init --source PATH --ref COMMIT [--profile NAME] [--target codex|claude|both] [--apply]
  pskills install --workflow NAME [--source PATH] [--apply]
  pskills update --ref COMMIT [--target both] [--source PATH] [--apply]
  pskills doctor [--project PATH]
  pskills migrate [--project PATH] [--dry-run]
Migration is read-only.
All mutations default to dry-run; --apply explicitly writes. --dry-run is optional; --diff adds a bounded text diff to preview.
--project defaults to cwd; PSKILLS_SOURCE may supply source. No network or agent calls.`;
try {
  const [action,...args]=process.argv.slice(2);
  if (!action || ['--help','-h','help'].includes(action)) console.log(help);
  else {
    if (!['init','install','update','doctor','migrate'].includes(action)) throw new Error('Unknown command');
    const {values:v}=parseArgs({args,options:{project:{type:'string'},source:{type:'string'},ref:{type:'string'},target:{type:'string'},profile:{type:'string'},workflow:{type:'string',multiple:true},apply:{type:'boolean'},diff:{type:'boolean'},'dry-run':{type:'boolean'}}});
    if (v.apply && (v['dry-run']||v.diff)) throw new Error('Choose --apply or --dry-run');
    if (action==='doctor' && Object.keys(v).some(k=>k!=='project')) throw new Error('doctor accepts --project only');
    if (action==='install' && (v.ref || v.target || (!v.workflow?.length && !v.profile))) throw new Error('install adds workflows/profile at locked ref');
    if (action==='update' && (v.profile || v.workflow)) throw new Error('update changes revision or adds a runtime');
    if (action==='migrate' && Object.keys(v).some(k=>!['project','dry-run'].includes(k))) throw new Error('migrate is read-only; accepts --project and --dry-run only');
    const opts={...v,action,project:v.project??process.cwd(),source:v.source??process.env.PSKILLS_SOURCE};
    const result=action==='migrate'?audit(opts.project):action==='doctor'?{...doctor(opts.project),environment:environment(),migration:audit(opts.project)}:v.apply?report(apply(opts),'applied'):report(plan(opts),'preview',v.diff);
    console.log(JSON.stringify(result,null,2));
    if (result.status==='blocked'||result.conflicts?.length) process.exitCode=2;
  }
} catch (error) { console.error(JSON.stringify({status:'blocked',reason:error.message})); process.exitCode=2; }
