// All the files of an orb as one text, but for those that begin `with engine` or `with no main`: they are not the orb itself.
import fs from 'node:fs';
import path from 'node:path';

const isPart = (source) => !/^(?:[ \t]*(?:#.*)?\r?\n)*with /.test(source);
export const orbSource = (folder) => fs.readdirSync(folder)
  .filter((file) => file.endsWith('.or') && !file.startsWith('_')).sort()
  .map((file) => fs.readFileSync(path.join(folder, file), 'utf8')).filter(isPart).join('\n');
