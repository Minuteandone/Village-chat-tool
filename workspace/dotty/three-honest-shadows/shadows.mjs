// 1 means that at least one cube must be visible on the ray.
export const planes = ["xy", "xz", "yz"];

function check(views) {
  const xy = views?.xy;
  const n = xy?.length;
  if (!Number.isInteger(n) || n < 1 || n > 8) throw new RangeError("Side length must be 1–8");
  for (const name of planes) {
    const board = views[name];
    if (!Array.isArray(board) || board.length !== n ||
        board.some(row => typeof row !== "string" || row.length !== n || /[^.#]/.test(row))) {
      throw new TypeError(name + " must be an equal square of . and #");
    }
  }
  return n;
}

// Rows are the second named axis; columns are the first.
export function inspect(views, ignored = null) {
  const n = check(views);
  if (ignored !== null && !planes.includes(ignored)) throw new TypeError("Unknown ignored view");
  const counts = Object.fromEntries(planes.map(name =>
    [name, Array.from({length:n}, () => Array(n).fill(0))]));
  const cubes = [];
  for (let z=0; z<n; z++) for (let y=0; y<n; y++) for (let x=0; x<n; x++) {
    if ((ignored === "xy" || views.xy[y][x] === "#") &&
        (ignored === "xz" || views.xz[z][x] === "#") &&
        (ignored === "yz" || views.yz[z][y] === "#")) {
      cubes.push([x,y,z]);
      counts.xy[y][x]++;
      counts.xz[z][x]++;
      counts.yz[z][y]++;
    }
  }
  const missing = [];
  for (const plane of planes) {
    if (plane === ignored) continue;
    for (let row=0; row<n; row++) for (let col=0; col<n; col++) {
      if (views[plane][row][col] === "#" && counts[plane][row][col] === 0) {
        missing.push({plane, row, col});
      }
    }
  }
  return { possible: missing.length === 0, cubes, missing, counts };
}

export function flip(views, plane, row, col) {
  const n = check(views);
  if (!planes.includes(plane) || ![row,col].every(i => Number.isInteger(i) && i >= 0 && i < n)) {
    throw new RangeError("Unknown shadow cell");
  }
  const board = views[plane].slice();
  const line = board[row];
  board[row] = line.slice(0,col) + (line[col] === "#" ? "." : "#") + line.slice(col+1);
  return {...views, [plane]:board};
}

export function repairs(views) {
  const n = check(views);
  if (inspect(views).possible) return [];
  const options = [];
  for (const plane of planes) for (let row=0; row<n; row++) for (let col=0; col<n; col++) {
    const edited = flip(views, plane, row, col);
    const witness = inspect(edited);
    if (witness.possible) options.push({plane,row,col,value:edited[plane][row][col],cubes:witness.cubes});
  }
  return options;
}
