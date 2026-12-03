import { execFileSync } from 'node:child_process';
import { readFileSync, realpathSync } from 'node:fs';
import { resolve, relative, sep, isAbsolute } from 'node:path';
import { pathToFileURL } from 'node:url';

const list = value => Array.isArray(value) && value.length > 0;
const validPath = path => typeof path === 'string' && path.length > 0 && !/[\\:\x00-\x1f\uFFFD]/.test(path) && path.replace(/\/$/, '').split('/').every(part => part && part !== '.' && part !== '..');
const matches = (path, rule) => rule.endsWith('/') ? path.startsWith(rule) : path === rule;

export function validateMap(map) {
  if (!map || map.version !== 1 || !map.groups || Array.isArray(map.groups) || typeof map.groups !== 'object') throw new Error('Invalid map version or groups');
  const ids = Object.keys(map.groups);
  if (!ids.length || ids.some(id => !/^[a-z0-9-]+$/.test(id) || !list(map.groups[id]) || map.groups[id].some(arg => typeof arg !== 'string' || !arg.trim()))) throw new Error('Invalid group or argv');
  if (!list(map.full) || new Set(map.full).size !== ids.length || map.full.some(id => !ids.includes(id)) || map.full.length !== ids.length) throw new Error('Full suite must include every group exactly once');
  if (!Array.isArray(map.critical) || map.critical.some(path => !validPath(path)) || !list(map.rules)) throw new Error('Invalid critical paths or rules');
  for (const rule of map.rules) {
    if (!rule || !list(rule.paths) || rule.paths.some(path => !validPath(path)) || !list(rule.groups) || rule.groups.some(id => !ids.includes(id))) throw new Error('Invalid mapping rule');
  }
  return map;
}

export function selectTests(map, changes, { phase = 'iteration', risk = 'T1', uncertainty = null } = {}) {
  validateMap(map);
  const full = reason => ({ mode: 'full', reason, groups: map.full, requiredFullBeforeMerge: true });
  if (phase !== 'iteration' || risk === 'T3' || !['T0', 'T1', 'T2'].includes(risk)) return full('gate or critical risk');
  if (uncertainty) return full(uncertainty);
  if (!Array.isArray(changes) || !changes.length) return full('no confirmed changed paths');
  const selected = new Set();
  for (const change of changes) {
    if (!change || !validPath(change.path) || !['A', 'M'].includes(change.status)) return full('deleted, renamed or unsupported change');
    if (map.critical.some(rule => matches(change.path, rule))) return full('critical path: ' + change.path);
    const rules = map.rules.filter(rule => rule.paths.some(path => matches(change.path, path)));
    if (!rules.length) return full('unmapped path: ' + change.path);
    for (const rule of rules) for (const id of rule.groups) selected.add(id);
  }
  return { mode: selected.size === map.full.length ? 'full' : 'selected', reason: 'matched reviewed path rules', groups: map.full.filter(id => selected.has(id)), requiredFullBeforeMerge: true };
}

const git = (root, args) => execFileSync('git', ['-C', root, ...args], { encoding: 'utf8', maxBuffer: 8 * 1024 * 1024, stdio: ['ignore', 'pipe', 'pipe'] });
export function inspectGit(root, base, config) {
  try {
    const head = git(root, ['rev-parse', '--verify', 'HEAD^{commit}']).trim();
    const parent = git(root, ['rev-parse', '--verify', '--end-of-options', base + '^{commit}']).trim();
    if (git(root, ['rev-parse', '--show-prefix']).trim()) return { changes: [], uncertainty: 'root must be repository root' };
    if (git(root, ['status', '--porcelain=v1', '-z', '--untracked-files=all', '--ignore-submodules=none'])) return { changes: [], uncertainty: 'dirty or untracked worktree', head, base: parent };
    git(root, ['merge-base', '--is-ancestor', parent, head]);
    const raw = git(root, ['diff', '--no-ext-diff', '--no-renames', '--name-status', '-z', parent, head, '--']);
    const fields = raw.split('\0'); fields.pop();
    if (fields.length % 2) throw new Error('Unexpected Git diff format');
    const changes = [];
    for (let i = 0; i < fields.length; i += 2) changes.push({ status: fields[i], path: fields[i + 1] });
    const configPath = relative(realpathSync(root), realpathSync(config)).split(sep).join('/');
    if (!validPath(configPath) || isAbsolute(configPath)) return { changes, uncertainty: 'test map outside repository', head, base: parent };
    git(root, ['ls-files', '--error-unmatch', '--', configPath]);
    if (changes.some(change => change.path === configPath)) return { changes, uncertainty: 'test map changed', head, base: parent };
    return { changes, head, base: parent };
  } catch { return { changes: [], uncertainty: 'Git evidence unavailable or base not an ancestor' }; }
}

function main() {
  const args = process.argv.slice(2);
  if (args.length < 3 || args.length > 5) throw new Error('Usage: node select-tests.mjs <repo-root> <map.json> <base-ref> [iteration|merge|release] [T0|T1|T2|T3]');
  const [rootArg, mapArg, base, phase = 'iteration', risk = 'T1'] = args;
  if (!['iteration', 'merge', 'release'].includes(phase) || !['T0', 'T1', 'T2', 'T3'].includes(risk)) throw new Error('Invalid phase or risk');
  const root = resolve(rootArg), config = resolve(mapArg);
  const map = validateMap(JSON.parse(readFileSync(config, 'utf8')));
  const evidence = inspectGit(root, base, config);
  const plan = selectTests(map, evidence.changes, { phase, risk, uncertainty: evidence.uncertainty });
  console.log(JSON.stringify({ ...plan, phase, risk, base: evidence.base ?? null, head: evidence.head ?? null, changes: evidence.changes, commands: plan.groups.map(id => ({ id, argv: map.groups[id] })) }, null, 2));
}
if (process.argv[1] && import.meta.url === pathToFileURL(resolve(process.argv[1])).href) {
  try { main(); } catch (error) { console.error('Blocked: ' + error.message + '; run the project full suite manually.'); process.exitCode = 2; }
}
