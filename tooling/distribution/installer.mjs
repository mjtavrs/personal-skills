import fs from 'node:fs';
import path from 'node:path';
import { createHash, randomUUID } from 'node:crypto';
import { execFileSync } from 'node:child_process';

export const LOCK = 'pskills.lock.json';
const GUIDE = '.pskills/PROJECT-INSTRUCTIONS.md';
const TARGETS = ['codex', 'claude', 'both'];
const CLAUDE_BOOTSTRAP = Buffer.from('# CLAUDE.md\n\n@AGENTS.md\n');
const BOOTSTRAP = Buffer.from('# AGENTS.md\n\nRead and follow the installed [Personal Skills instructions](.pskills/PROJECT-INSTRUCTIONS.md) when applicable. Keep project-specific context, commands and constraints in this file.\n');
const claim = '.pskills-install.claim';
const need = (ok, message) => { if (!ok) throw new Error(message); };
const hash = bytes => createHash('sha256').update(bytes).digest('hex');
const sha = value => typeof value === 'string' && /^[a-f0-9]{40}$/.test(value);
const id = value => typeof value === 'string' && /^[a-z0-9-]+$/.test(value);
const list = value => Array.isArray(value) && value.every(id) && new Set(value).size === value.length;
const json = value => Buffer.from(JSON.stringify(value, null, 2) + '\n');
const own = (obj, key) => Object.hasOwn(obj, key);
const object = value => value !== null && typeof value === 'object' && !Array.isArray(value);

function safeRelative(rel) {
  return typeof rel === 'string' && rel.length > 0 && rel.split('/').every(part => /^[A-Za-z0-9._-]+$/.test(part) && !['.', '..', '.git'].includes(part.toLowerCase()) && !part.endsWith('.') && !/^(con|prn|aux|nul|com[1-9]|lpt[1-9])(?:\.|$)/i.test(part));
}
function safeTarget(rel) {
  return safeRelative(rel) && (rel.startsWith('.pskills/') || /^\.agents\/skills\/[a-z0-9-]+\/SKILL\.md$/.test(rel) || /^\.codex\/agents\/[a-z0-9-]+\.toml$/.test(rel) || /^\.claude\/agents\/[a-z0-9-]+\.md$/.test(rel) || /^\.claude\/skills\/[a-z0-9-]+\/SKILL\.md$/.test(rel));
}
function checkUnique(paths) {
  const folded = paths.map(p => p.toLowerCase());
  need(new Set(folded).size === folded.length, 'Case-insensitive path collision');
  for (const p of folded) need(!folded.some(q => q.startsWith(p + '/')), 'File/directory collision: ' + p);
}
function stat(p) { try { return fs.lstatSync(p); } catch (e) { if (e.code === 'ENOENT') return null; throw e; } }
function rootDir(p) { const r = fs.realpathSync(p); need(fs.statSync(r).isDirectory(), 'Not a directory: ' + p); return r; }
// Reject linked ancestors, junctions, unexpected types and case-only aliases.
function location(root, rel, create = false) {
  need(safeRelative(rel), 'Unsafe path: ' + rel);
  let dir = root;
  const parts = rel.split('/');
  for (const [i, part] of parts.entries()) {
    const last = i === parts.length - 1;
    if (stat(dir)) {
      const aliases = fs.readdirSync(dir).filter(name => name.toLowerCase() === part.toLowerCase());
      need(aliases.every(name => name === part), 'Case alias: ' + rel);
    }
    const p = path.join(dir, part), s = stat(p);
    if (s) {
      need(!s.isSymbolicLink() && (last ? s.isFile() : s.isDirectory()), 'Linked or incompatible path: ' + rel);
    } else if (!last && create) fs.mkdirSync(p);
    dir = p;
  }
  return dir;
}
function existing(root, rel) { const p = location(root, rel); return stat(p) ? fs.readFileSync(p) : null; }
const git = (root, args) => execFileSync('git', ['--no-replace-objects', '-C', root, ...args], { maxBuffer: 16 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
function sourceReader(source, ref, project) {
  const root = rootDir(source);
  need(root !== project && !root.startsWith(project + path.sep) && !project.startsWith(root + path.sep), 'Source and project must be separate');
  need(sha(ref) && git(root, ['cat-file', '-t', ref]).toString().trim() === 'commit', 'Use an exact local commit SHA');
  const tree = git(root, ['ls-tree', '-r', '-z', ref]).toString('utf8').split('\0').filter(Boolean);
  const entries = new Map(tree.map(row => { const i = row.indexOf('\t'); return [row.slice(i + 1), row.slice(0, i).split(' ')]; }));
  return rel => {
    need(safeRelative(rel), 'Unsafe source path');
    const entry = entries.get(rel);
    need(entry && ['100644', '100755'].includes(entry[0]) && entry[1] === 'blob', 'Missing/nonregular source: ' + rel);
    return git(root, ['cat-file', 'blob', entry[2]]);
  };
}
function catalog(read) {
  const data = JSON.parse(read('tooling/distribution/catalog.json'));
  need(data.version === 1 && object(data.modules) && object(data.profiles) && own(data.modules, 'core'), 'Invalid catalog');
  for (const [name, module] of Object.entries(data.modules)) {
    need(id(name) && object(module) && list(module.requires) && Array.isArray(module.files) && module.files.length, 'Invalid module: ' + name);
    for (const f of module.files) need(object(f) && safeRelative(f.from) && safeTarget(f.to), 'Invalid mapping: ' + name);
  }
  for (const [name, modules] of Object.entries(data.profiles)) need(id(name) && list(modules) && modules.length, 'Invalid profile');
  return data;
}
function resolveModules(data, requested) {
  const done = new Set(), visiting = new Set();
  function visit(name) {
    need(own(data.modules, name) && !visiting.has(name), 'Unknown module or dependency cycle: ' + name);
    if (done.has(name)) return;
    visiting.add(name);
    for (const dep of data.modules[name].requires) visit(dep);
    visiting.delete(name); done.add(name);
  }
  for (const name of ['core', ...requested]) visit(name);
  return [...done].sort();
}
function readLock(root) {
  const bytes = existing(root, LOCK);
  if (!bytes) return null;
  const lock = JSON.parse(bytes);
  need(lock.version === 1 && TARGETS.includes(lock.target) && sha(lock.ref) && list(lock.modules) && lock.modules.includes('core') && object(lock.files) && own(lock.files, GUIDE), 'Invalid lock');
  for (const [rel, value] of Object.entries(lock.files)) need(safeTarget(rel) && typeof value === 'string' && /^[a-f0-9]{64}$/.test(value), 'Invalid lock path/hash');
  checkUnique(Object.keys(lock.files));
  return { lock, bytes };
}
export function plan(opts) {
  const root = rootDir(opts.project), prior = readLock(root);
  need(opts.action === 'init' ? !prior : prior, opts.action === 'init' ? 'Project already initialized' : 'Initialize project first');
  const target = opts.target ?? prior?.lock.target ?? 'codex';
  need(TARGETS.includes(target), 'Unknown runtime target');
  need(!prior || target === prior.lock.target || target === 'both', 'Runtime removal requires manual migration');
  const ref = opts.action === 'install' ? prior.lock.ref : opts.ref;
  need(sha(ref), 'Explicit 40-character commit SHA required');
  need(opts.source, 'Set --source or PSKILLS_SOURCE to a trusted checkout');
  const read = sourceReader(opts.source, ref, root), data = catalog(read);
  const requested = [...(prior?.lock.modules ?? [])];
  if (opts.profile !== undefined) {
    need(own(data.profiles, opts.profile), 'Unknown profile: ' + opts.profile);
    requested.push(...data.profiles[opts.profile]);
  }
  requested.push(...(opts.workflow ?? []));
  const modules = resolveModules(data, requested);
  const desired = new Map();
  for (const module of modules) for (const f of data.modules[module].files) {
    need(!desired.has(f.to), 'Duplicate target: ' + f.to);
    if (f.to.startsWith('.agents/skills/')) {
      if (target !== 'claude') desired.set(f.to, read(f.from));
      // Both uses native copies for explicit compatibility; audit same-name discovery.
      if (target !== 'codex') desired.set(f.to.replace('.agents/', '.claude/'), read(f.from));
    } else if (f.to.startsWith('.codex/agents/')) {
      if (target !== 'claude') desired.set(f.to, read(f.from));
      if (target !== 'codex') {
        const name = path.basename(f.to, '.toml');
        desired.set('.claude/agents/' + name + '.md', read('agents/claude/' + name + '.md'));
      }
    } else desired.set(f.to, read(f.from));
  }
  need(desired.has(GUIDE), 'Catalog missing project instructions');
  checkUnique([...desired.keys()]);
  const changes = [], conflicts = [];
  for (const [rel, value] of Object.entries(prior?.lock.files ?? {})) if (!desired.has(rel)) conflicts.push({ path: rel, reason: 'Upstream removed managed file; manual migration required' });
  for (const [rel, bytes] of desired) {
    try {
      const before = existing(root, rel), old = prior?.lock.files[rel];
      if (old !== undefined && (!before || hash(before) !== old)) conflicts.push({path: rel, reason: 'Managed file missing or locally modified'});
      else if (old === undefined && before) conflicts.push({path: rel, reason: 'Unmanaged file exists (not adopted)'});
      else if (!before || !before.equals(bytes)) changes.push({rel,before,bytes});
    } catch (error) { conflicts.push({path:rel,reason:error.message}); }
  }
  // Existing AGENTS.md is never a managed file, never overwritten or adopted.
  const agents = existing(root, 'AGENTS.md');
  if (!agents && opts.action === 'init') changes.push({rel:'AGENTS.md',before:null,bytes:BOOTSTRAP});
  const linked = agents ? agents.toString('utf8').includes(GUIDE) : opts.action === 'init';
  const claude = target === 'codex' ? null : existing(root, 'CLAUDE.md');
  if (target !== 'codex' && !claude && (opts.action === 'init' || prior?.lock.target === 'codex')) changes.push({rel:'CLAUDE.md',before:null,bytes:CLAUDE_BOOTSTRAP});
  const manualClaudeMerge = target !== 'codex' && (claude ? !/^@AGENTS\.md\s*$/m.test(claude.toString('utf8')) : !changes.some(c=>c.rel==='CLAUDE.md'));
  const lock = {version:1,target,ref,modules,files:Object.fromEntries([...desired].sort(([a],[b])=>a.localeCompare(b,'en')).map(([rel,bytes])=>[rel,hash(bytes)]))};
  const lockBytes = json(lock);
  if (!prior || !prior.bytes.equals(lockBytes)) changes.push({rel:LOCK,before:prior?.bytes ?? null,bytes:lockBytes});
  return {root,ref,target,modules,changes,conflicts,manualAgentsMerge:!linked,manualClaudeMerge};
}
function write(root, rel, before, bytes) {
  const current = existing(root, rel);
  need(before === null ? current === null : current?.equals(before), 'File changed after planning: ' + rel);
  const target = location(root, rel, true);
  const tmp = path.join(path.dirname(target), '.pskills-' + randomUUID() + '.tmp');
  try {
    fs.writeFileSync(tmp, bytes, {flag:'wx'});
    if (before === null) fs.linkSync(tmp,target); // atomic create without replacing an existing file
    else { need(existing(root,rel)?.equals(before), 'Concurrent change: ' + rel); fs.renameSync(tmp,target); }
  }
  finally { if (stat(tmp)) fs.unlinkSync(tmp); }
}
export function apply(opts) {
  const root = rootDir(opts.project), claimPath = location(root,claim);
  const fd = fs.openSync(claimPath,'wx');
  const completed = [];
  try {
    const p = plan(opts);
    need(p.conflicts.length === 0, 'Conflicts: ' + JSON.stringify(p.conflicts));
    for (const c of p.changes) { write(root,c.rel,c.before,c.bytes); completed.push(c); }
    return p;
  } catch (error) {
    const rollback = [];
    for (const c of completed.reverse()) {
      try {
        need(existing(root,c.rel)?.equals(c.bytes), 'Changed during rollback');
        if (c.before === null) fs.unlinkSync(location(root,c.rel));
        else write(root,c.rel,c.bytes,c.before);
      } catch { rollback.push(c.rel); }
    }
    if (rollback.length) throw new Error(error.message + '; incomplete rollback: ' + rollback.join(', '));
    throw error;
  } finally { fs.closeSync(fd); fs.unlinkSync(claimPath); }
}
function textDiff(before, after) {
  if ((before?.length ?? 0) + after.length > 131072) return { omitted:'size limit' };
  try {
    const decode = bytes => new TextDecoder('utf-8',{fatal:true}).decode(bytes);
    const a = before ? decode(before).split('\n') : [], b = decode(after).split('\n');
    if (a.some(l=>l.includes('\0')) || b.some(l=>l.includes('\0'))) return { omitted:'binary' };
    let start=0, end=0;
    while(start<Math.min(a.length,b.length) && a[start]===b[start]) start++;
    while(end<Math.min(a.length,b.length)-start && a[a.length-1-end]===b[b.length-1-end]) end++;
    return {startLine:start+1,removed:a.slice(start,a.length-end),added:b.slice(start,b.length-end)};
  } catch { return { omitted:'not UTF-8' }; }
}
export function report(p, status, diff=false) {
  return {status,ref:p.ref,target:p.target,modules:p.modules,changes:p.changes.map(c=>({path:c.rel,action:c.before?'update':'create',beforeSHA256:c.before?hash(c.before):null,afterSHA256:hash(c.bytes),...(diff?{textDiff:textDiff(c.before,c.bytes)}:{})})),conflicts:p.conflicts,manualAgentsMerge:p.manualAgentsMerge,manualClaudeMerge:p.manualClaudeMerge};
}
export function doctor(project) {
  const root = rootDir(project), prior = readLock(root);
  need(prior, 'Initialize project first');
  const problems = [];
  if (stat(path.join(root,claim))) problems.push({path:claim,reason:'Installation in progress or interrupted; inspect before removing claim'});
  for (const [rel, expected] of Object.entries(prior.lock.files)) {
    try { const bytes=existing(root,rel); if (!bytes || hash(bytes)!==expected) problems.push({path:rel,reason:'Missing or modified'}); }
    catch (error) { problems.push({path:rel,reason:error.message}); }
  }
  const agents = existing(root,'AGENTS.md');
  return {status:problems.length?'blocked':'ok',ref:prior.lock.ref,target:prior.lock.target,modules:prior.lock.modules,problems,manualAgentsMerge:!agents?.toString('utf8').includes(GUIDE),manualClaudeMerge:prior.lock.target!=='codex'&&!/^@AGENTS\.md\s*$/m.test(existing(root,'CLAUDE.md')?.toString('utf8')??''),runtimeVerified:false,notes:['File integrity only; verify Codex discovery, Python, Docker, MCP and isolation separately.']};
}
