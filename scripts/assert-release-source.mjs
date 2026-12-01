import {execFileSync} from 'node:child_process';

const git = (...args) => execFileSync('git', args, {encoding:'utf8'}).trim();
const fail = message => {
  console.error(`Release source guard failed: ${message}`);
  process.exitCode = 1;
};

let head;
let canonical;
try {
  head = git('rev-parse', 'HEAD');
  canonical = git('rev-parse', 'origin/master');
} catch {
  fail('fetch origin and run this command from the website repository.');
  process.exit();
}

const changes = git('status', '--porcelain=v1', '--untracked-files=all');
if (changes) {
  const count = changes.split('\n').length;
  fail(`the deployment checkout has ${count} changed or untracked path${count === 1 ? '' : 's'}. Preserve and review them before release.`);
}

try {
  execFileSync('git', ['merge-base', '--is-ancestor', 'origin/master', 'HEAD'], {stdio:'ignore'});
} catch {
  fail(`HEAD ${head.slice(0,7)} is behind or unrelated to origin/master ${canonical.slice(0,7)}. Reconcile onto the canonical release first.`);
}

if (!process.exitCode) {
  console.log(`Release source is clean and contains canonical master (${canonical.slice(0,7)}..${head.slice(0,7)}).`);
}
