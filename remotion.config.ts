import {Config} from '@remotion/cli/config';
import fs from 'fs';
// Di server cloud Claude pakai Chromium yang sudah terpasang; di GitHub Actions Remotion unduh sendiri.
const local = '/opt/pw-browsers/chromium_headless_shell-1243/chrome-headless-shell-linux64/chrome-headless-shell';
if (fs.existsSync(local)) Config.setBrowserExecutable(local);
Config.setConcurrency(4);
