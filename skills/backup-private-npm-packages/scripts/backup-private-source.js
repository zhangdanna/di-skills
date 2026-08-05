#!/usr/bin/env node
/**
 * 从 Git 导出私有包源码到 backup/@{scope}/{pkg}-{version}/
 *
 * 用法：
 *   node backup-private-source.js --config backup/source-config.json --project .
 *
 * source-config.json 示例见 source-config.example.json
 */
const fs = require('fs');
const path = require('path');
const os = require('os');
const { execSync } = require('child_process');

function parseArgs(argv) {
  const opts = { project: process.cwd(), config: 'backup/source-config.json' };
  for (let i = 2; i < argv.length; i += 1) {
    if (argv[i] === '--config' && argv[i + 1]) {
      opts.config = argv[i + 1];
      i += 1;
    } else if (argv[i] === '--project' && argv[i + 1]) {
      opts.project = argv[i + 1];
      i += 1;
    }
  }
  return opts;
}

function sh(cmd, cwd) {
  return execSync(cmd, { cwd, encoding: 'utf8', stdio: ['pipe', 'pipe', 'pipe'] }).trim();
}

function findVersionCommit(repoPath, version, pkgJsonPath) {
  const commits = sh(`git log --all --format=%H -- "${pkgJsonPath.replace(/\\/g, '/')}"`, repoPath)
    .split('\n')
    .filter(Boolean);
  for (let i = 0; i < commits.length; i += 1) {
    const c = commits[i];
    try {
      const content = sh(`git show ${c}:${pkgJsonPath.replace(/\\/g, '/')}`, repoPath);
      if (new RegExp(`"version"\\s*:\\s*"${version.replace(/\./g, '\\.')}"`).test(content)) {
        return c;
      }
    } catch (e) {
      // commit 可能不含该路径
    }
  }
  return null;
}

function ensureRepo(repoUrl, repoDir) {
  if (fs.existsSync(path.join(repoDir, '.git'))) {
    sh('git fetch --all --tags', repoDir);
    return;
  }
  fs.mkdirSync(path.dirname(repoDir), { recursive: true });
  sh(`git clone --no-single-branch "${repoUrl}" "${repoDir}"`, process.cwd());
}

function exportArchive(repoPath, commit, subPath, destDir) {
  const tmpZip = path.join(os.tmpdir(), `backup-export-${Date.now()}.zip`);
  const archivePath = subPath ? `${commit} ${subPath}` : commit;
  sh(`git archive --format=zip -o "${tmpZip}" ${archivePath}`, repoPath);

  fs.mkdirSync(destDir, { recursive: true });
  if (process.platform === 'win32') {
    sh(`powershell -NoProfile -Command "Expand-Archive -Path '${tmpZip}' -DestinationPath '${destDir}' -Force"`, process.cwd());
  } else {
    sh(`unzip -o "${tmpZip}" -d "${destDir}"`, process.cwd());
  }
  fs.unlinkSync(tmpZip);

  if (subPath) {
    const nested = path.join(destDir, subPath.replace(/\//g, path.sep));
    if (fs.existsSync(nested)) {
      fs.readdirSync(nested).forEach((name) => {
        fs.renameSync(path.join(nested, name), path.join(destDir, name));
      });
      fs.rmSync(path.join(destDir, 'packages'), { recursive: true, force: true });
    }
  }
}

function writeMeta(destDir, meta) {
  const lines = Object.keys(meta).map((k) => `${k}: ${meta[k]}`);
  fs.writeFileSync(path.join(destDir, 'SOURCE.meta.txt'), `${lines.join('\n')}\n`);
}

function main() {
  const opts = parseArgs(process.argv);
  const root = path.resolve(opts.project);
  const configPath = path.join(root, opts.config);

  if (!fs.existsSync(configPath)) {
    console.error(`Config not found: ${configPath}`);
    console.error('Copy scripts/source-config.example.json to backup/source-config.json');
    process.exit(1);
  }

  const config = JSON.parse(fs.readFileSync(configPath, 'utf8'));
  const scope = config.scope || '@bairong';
  const scopeFolder = scope.replace('@', '');
  const backupRoot = path.join(root, config.backupRoot || 'backup', `@${scopeFolder}`);
  const reposRoot = path.join(backupRoot, '_repos');

  fs.mkdirSync(reposRoot, { recursive: true });

  const results = [];
  (config.packages || []).forEach((pkg) => {
    const repoKey = pkg.repoKey || pkg.name.split('/').pop();
    const repoDir = path.join(reposRoot, repoKey);
    console.log(`\n>>> ${pkg.name}@${pkg.version}`);

    ensureRepo(pkg.git, repoDir);
    if (pkg.branch) {
      sh(`git checkout ${pkg.branch}`, repoDir);
    }

    const pkgJsonPath = pkg.monorepoPath
      ? path.join(pkg.monorepoPath, 'package.json').replace(/\\/g, '/')
      : 'package.json';
    const commit =
      pkg.commit || findVersionCommit(repoDir, pkg.version, pkgJsonPath);
    if (!commit) {
      console.error(`  commit not found for version ${pkg.version}`);
      return;
    }

    const folderName = `${pkg.folder || repoKey}-${pkg.version}`;
    const destDir = path.join(backupRoot, folderName);
    if (fs.existsSync(destDir)) fs.rmSync(destDir, { recursive: true, force: true });

    exportArchive(repoDir, commit, pkg.monorepoPath || null, destDir);
    writeMeta(destDir, {
      package: folderName,
      version: pkg.version,
      commit,
      repo: pkg.git,
      ...(pkg.monorepoPath ? { monorepoPath: pkg.monorepoPath } : {}),
      ...(pkg.branch ? { branch: pkg.branch } : {}),
      exportedAt: new Date().toISOString(),
    });

    const hasSrc = fs.existsSync(path.join(destDir, 'src'));
    console.log(`  exported → ${folderName} (src=${hasSrc})`);
    results.push({ name: pkg.name, version: pkg.version, folder: folderName, commit, hasSrc });
  });

  const summaryPath = path.join(root, config.backupRoot || 'backup', 'source-export-summary.json');
  fs.writeFileSync(summaryPath, `${JSON.stringify({ exportedAt: new Date().toISOString(), results }, null, 2)}\n`);
  console.log(`\nWrote ${summaryPath} (${results.length} packages)`);
}

main();
