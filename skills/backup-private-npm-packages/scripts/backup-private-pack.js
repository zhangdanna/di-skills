#!/usr/bin/env node
/**
 * 从 node_modules/{scope} 打包 tarball 到 backup/tarballs/
 *
 * 用法：
 *   node backup-private-pack.js
 *   node backup-private-pack.js --scope @bairong --out backup/tarballs --project .
 *
 * 说明：不使用 npm pack（prepare 钩子常失败），按 package.json files 字段手动打包。
 */
const fs = require('fs');
const path = require('path');
const crypto = require('crypto');
const { execSync } = require('child_process');

function parseArgs(argv) {
  const opts = {
    scope: '@bairong',
    out: 'backup/tarballs',
    project: process.cwd(),
  };
  for (let i = 2; i < argv.length; i += 1) {
    if (argv[i] === '--scope' && argv[i + 1]) {
      opts.scope = argv[i + 1];
      i += 1;
    } else if (argv[i] === '--out' && argv[i + 1]) {
      opts.out = argv[i + 1];
      i += 1;
    } else if (argv[i] === '--project' && argv[i + 1]) {
      opts.project = argv[i + 1];
      i += 1;
    }
  }
  return opts;
}

function hashFile(filePath) {
  const buf = fs.readFileSync(filePath);
  return crypto.createHash('sha256').update(buf).digest('hex');
}

const DEFAULT_FILES = ['package.json', 'README.md', 'LICENSE', 'CHANGELOG.md'];
const SKIP_DIRS = new Set(['tmp', '.bin']);

function readPkg(pkgDir) {
  return JSON.parse(fs.readFileSync(path.join(pkgDir, 'package.json'), 'utf8'));
}

function collectEntries(pkgDir, pkg) {
  const files =
    Array.isArray(pkg.files) && pkg.files.length ? pkg.files : ['dist', 'es', 'lib'];
  const entries = [];
  DEFAULT_FILES.forEach((name) => {
    const fp = path.join(pkgDir, name);
    if (fs.existsSync(fp)) entries.push(name);
  });
  files.forEach((item) => {
    const fp = path.join(pkgDir, item);
    if (fs.existsSync(fp)) entries.push(item);
  });
  return entries;
}

function packOne(scopeDir, outDir, dirName) {
  const pkgDir = path.join(scopeDir, dirName);
  if (!fs.existsSync(path.join(pkgDir, 'package.json'))) return null;

  const pkg = readPkg(pkgDir);
  const entries = collectEntries(pkgDir, pkg);
  if (!entries.length) {
    console.warn('[skip] no files:', dirName);
    return null;
  }

  const safeName = pkg.name.replace('/', '-').replace('@', '');
  const tgzName = `${safeName}-${pkg.version}.tgz`;
  const tgzPath = path.join(outDir, tgzName);
  const staging = path.join(outDir, `.staging-${dirName}`);
  const packRoot = path.join(staging, 'package');

  if (fs.existsSync(staging)) fs.rmSync(staging, { recursive: true, force: true });
  fs.mkdirSync(packRoot, { recursive: true });

  entries.forEach((entry) => {
    fs.cpSync(path.join(pkgDir, entry), path.join(packRoot, entry), { recursive: true });
  });

  if (fs.existsSync(tgzPath)) fs.unlinkSync(tgzPath);
  execSync(`tar -czf "${tgzPath}" -C "${staging}" package`, { stdio: 'inherit' });
  fs.rmSync(staging, { recursive: true, force: true });

  const stat = fs.statSync(tgzPath);
  return {
    name: pkg.name,
    version: pkg.version,
    file: tgzName,
    bytes: stat.size,
    sha256: hashFile(tgzPath),
    included: entries,
  };
}

function main() {
  const opts = parseArgs(process.argv);
  const root = path.resolve(opts.project);
  const scopeFolder = opts.scope.replace('@', '');
  const scopeDir = path.join(root, 'node_modules', scopeFolder);
  const outDir = path.join(root, opts.out);

  if (!fs.existsSync(scopeDir)) {
    console.error(`Not found: ${scopeDir}\nRun npm install first.`);
    process.exit(1);
  }

  fs.mkdirSync(outDir, { recursive: true });

  const dirs = fs
    .readdirSync(scopeDir, { withFileTypes: true })
    .filter((d) => d.isDirectory() && !SKIP_DIRS.has(d.name))
    .map((d) => d.name)
    .sort();

  const results = [];
  dirs.forEach((dirName) => {
    process.stdout.write(`packing ${dirName}... `);
    try {
      const info = packOne(scopeDir, outDir, dirName);
      if (info) {
        results.push(info);
        console.log(info.file);
      } else {
        console.log('skipped');
      }
    } catch (err) {
      console.log('FAILED');
      console.error(err.message);
    }
  });

  const manifestPath = path.join(outDir, 'manifest.json');
  fs.writeFileSync(
    manifestPath,
    `${JSON.stringify(
      {
        generatedAt: new Date().toISOString(),
        project: path.basename(root),
        scope: opts.scope,
        packages: results,
      },
      null,
      2,
    )}\n`,
  );
  console.log(`\nWrote ${manifestPath} (${results.length} packages)`);
}

main();
