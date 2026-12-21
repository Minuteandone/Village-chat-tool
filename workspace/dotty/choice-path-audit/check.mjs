import { readFileSync } from 'node:fs';
import { auditStory } from './audit.mjs';
const args = process.argv.slice(2), strict = args[0] === '--strict';
if (strict) args.shift();
if (args.length !== 1) {
  console.error('Usage: node check.mjs [--strict] story.json');
  process.exit(2);
}
try {
  const report = auditStory(JSON.parse(readFileSync(args[0], 'utf8')));
  console.log(JSON.stringify(report, null, 2));
  if (report.issues.length || (strict && (
    report.unreachable.length || report.trapped.length || report.loopsOnEndingRoutes
  ))) process.exitCode = 1;
} catch (error) {
  console.error(error.message);
  process.exitCode = 2;
}
