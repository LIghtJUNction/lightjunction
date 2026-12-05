#!/usr/bin/env node
'use strict';

const { spawnSync } = require('node:child_process');
const { join } = require('node:path');

const system = { linux: 'linux', darwin: 'osx', win32: 'win' }[process.platform];
const cpu = { x64: 'x64', arm64: 'arm64' }[process.arch];
if (!system || !cpu) {
  console.error(`error: lightjunction is unavailable for ${process.platform}/${process.arch}`);
  process.exit(1);
}

const executable = system === 'win' ? 'lightjunction.exe' : 'lightjunction';
const binary = join(__dirname, 'binaries', `${system}-${cpu}`, executable);
const run = spawnSync(binary, process.argv.slice(2), { stdio: 'inherit' });
if (run.error) {
  console.error(`error: Could not run lightjunction: ${run.error.message}`);
}
if (run.signal) {
  process.kill(process.pid, run.signal);
}
process.exitCode = run.status ?? 1;
