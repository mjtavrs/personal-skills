import { test } from 'node:test';
import assert from 'node:assert/strict';
import { mkdtempSync, writeFileSync, mkdirSync, rmSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { execFileSync } from 'node:child_process';
import { selectTests, validateMap, inspectGit } from './select-tests.mjs';

const map = { version: 1, groups: { unit: ['npm','test'], browser: ['npm','run','e2e'], lint: ['npm','run','lint'] }, full: ['unit','browser','lint'], critical: ['auth/','package.json'], rules: [{ paths: ['src/'], groups: ['unit'] }, { paths: ['src/ui/'], groups: ['browser','lint'] }] };
const c = (path, status = 'M') => ({ path, status });
test('targeted and overlapping rules, stable order', () => {
  assert.deepEqual(selectTests(map, [c('src/a.ts')]).groups, ['unit']);
  assert.equal(selectTests(map, [c('src/a.ts')]).mode, 'selected');
  assert.deepEqual(selectTests(map, [c('src/ui/a.ts'), c('src/a.ts')]).groups, map.full);
});
test('unknown, critical, removal, unsafe and empty changes expand', () => {
  for (const changes of [[c('src2/a')], [c('auth/a')], [c('package.json')], [c('src/a','D')], [c('src/../a')], [c('src/a','R100')], []]) assert.equal(selectTests(map, changes).mode, 'full');
});
test('risk, release, merge and uncertainty always expand', () => {
  for (const options of [{ risk: 'T3' }, { phase: 'release' }, { phase: 'merge' }, { uncertainty: 'dirty' }]) assert.deepEqual(selectTests(map, [c('src/a')], options).groups, map.full);
});
test('invalid maps block instead of selecting nothing', () => {
  assert.throws(() => validateMap({ ...map, full: ['unit'] }));
  assert.throws(() => validateMap({ ...map, rules: [{ paths: ['src/'], groups: ['missing'] }] }));
  assert.throws(() => validateMap({ ...map, critical: ['../private'] }));
});
test('real Git history, dirty state, deletion, map change and bad base', () => {
  const root = mkdtempSync(join(tmpdir(), 'impact-test-'));
  const git = (...args) => execFileSync('git', ['-C', root, ...args], { encoding: 'utf8', stdio: ['ignore','pipe','pipe'] }).trim();
  const put = (p, text) => writeFileSync(join(root,p), text);
  try {
    git('init','-q'); git('config','user.email','fixture@example.invalid'); git('config','user.name','Fixture');
    mkdirSync(join(root,'src')); put('src/a.ts','one\n'); put('map.json',JSON.stringify(map)); git('add','.'); git('commit','-qm','base');
    const base = git('rev-parse','HEAD'), config = join(root,'map.json');
    put('src/a.ts','two\n'); git('add','.'); git('commit','-qm','change');
    assert.deepEqual(inspectGit(root,base,config).changes,[c('src/a.ts')]);
    put('untracked','x'); assert.match(inspectGit(root,base,config).uncertainty,/dirty/); rmSync(join(root,'untracked'));
    git('rm','src/a.ts'); git('commit','-qm','delete'); assert.equal(inspectGit(root,base,config).changes[0].status,'D');
    put('map.json',JSON.stringify({...map,critical:[]})); git('add','.'); git('commit','-qm','map'); assert.match(inspectGit(root,base,config).uncertainty,/map changed/);
    assert.match(inspectGit(root,'not-a-ref',config).uncertainty,/Git evidence/);
  } finally { rmSync(root,{recursive:true,force:true}); }
});
