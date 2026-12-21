// Common route checker for the terminal and an offline browser reader.
export function auditStory(doc) {
  const issues = [], warn = (code, details) => issues.push({code, ...details});
  const result = {issues, unreachable: [], trapped: [], loopsOnEndingRoutes: false, pathCount: '0', endings: []};
  const record = value => value !== null && typeof value === 'object' && !Array.isArray(value);
  const nonempty = value => typeof value === 'string' && value.trim().length > 0;
  if (!record(doc) || !record(doc.scenes) || !Object.keys(doc.scenes).length) {
    warn('invalid-scenes', {});
    return result;
  }
  const keys = Object.keys(doc.scenes), known = new Set(keys);
  const edges = new Map(keys.map(key => [key, []]));
  const incoming = new Map(keys.map(key => [key, []]));
  const terminals = new Set();
  if (!nonempty(doc.title)) warn('missing-story-title', {});
  for (const scene of keys) {
    const s = doc.scenes[scene];
    if (!record(s)) { warn('invalid-scene', {scene}); continue; }
    if (!nonempty(s.title)) warn('missing-scene-title', {scene});
    if (!Array.isArray(s.text) || !s.text.length || !s.text.every(nonempty)) warn('missing-scene-text', {scene});
    const end = Object.hasOwn(s, 'ending');
    if (end && nonempty(s.ending)) terminals.add(scene);
    if (end && !nonempty(s.ending)) warn('invalid-ending', {scene});
    if (end && Object.hasOwn(s, 'choices')) warn('ending-has-choices', {scene});
    if (!end && (!Array.isArray(s.choices) || !s.choices.length)) warn('no-choices', {scene});
    if (end || !Array.isArray(s.choices)) continue;
    const labels = new Set();
    for (const [index, choice] of s.choices.entries()) {
      if (!Array.isArray(choice) || choice.length !== 2 || !choice.every(nonempty)) {
        warn('invalid-choice', {scene, index}); continue;
      }
      const [label, target] = choice;
      const signature = label.trim().replace(/\s+/g, ' ').toLowerCase();
      if (labels.has(signature)) warn('duplicate-label', {scene, index, label});
      labels.add(signature);
      if (!known.has(target)) { warn('broken-target', {scene, index, target}); continue; }
      edges.get(scene).push({target, label});
      incoming.get(target).push(scene);
    }
  }
  if (!nonempty(doc.start) || !known.has(doc.start)) {
    warn('invalid-start', {});
    return result;
  }

  const predecessor = new Map([[doc.start, null]]), reachable = [doc.start];
  for (let i = 0; i < reachable.length; i++) {
    const from = reachable[i];
    for (const {target, label} of edges.get(from)) {
      if (predecessor.has(target)) continue;
      predecessor.set(target, {from, label});
      reachable.push(target);
    }
  }
  const reachableEnds = reachable.filter(key => terminals.has(key));
  result.unreachable = keys.filter(key => !predecessor.has(key));
  const finishable = new Set(reachableEnds), reverse = [...reachableEnds];
  for (let i = 0; i < reverse.length; i++) {
    for (const p of incoming.get(reverse[i])) {
      if (!predecessor.has(p) || finishable.has(p)) continue;
      finishable.add(p);
      reverse.push(p);
    }
  }
  result.trapped = reachable.filter(key => !finishable.has(key));

  for (const scene of reachableEnds) {
    const steps = [];
    let current = scene;
    while (current !== doc.start) {
      const {from, label} = predecessor.get(current);
      steps.push({from, label, to: current});
      current = from;
    }
    result.endings.push({scene, ending: doc.scenes[scene].ending, steps: steps.reverse()});
  }

  // Ignore loops that cannot reach an ending: they contribute no complete routes.
  const productive = new Map([...finishable].map(key => [key, 0]));
  for (const key of productive.keys())
    for (const {target} of edges.get(key))
      if (productive.has(target)) productive.set(target, productive.get(target) + 1);
  const order = [...productive.keys()].filter(key => productive.get(key) === 0);
  for (let i = 0; i < order.length; i++)
    for (const {target} of edges.get(order[i]))
      if (productive.has(target) && (productive.set(target, productive.get(target)-1).get(target) === 0)) order.push(target);
  if (order.length < productive.size) {
    result.loopsOnEndingRoutes = true;
    result.pathCount = 'infinite';
    return result;
  }
  const counts = new Map();
  for (const key of order.reverse()) {
    counts.set(key, terminals.has(key) ? 1n :
      edges.get(key).reduce((sum, {target}) => sum + (counts.get(target) ?? 0n), 0n));
  }
  result.pathCount = String(counts.get(doc.start) ?? 0n);
  return result;
}
