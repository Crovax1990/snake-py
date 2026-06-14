import { GRID_SIZE } from './constants.js';
import { logImportant } from './logger.js';

const DIRS = [{ dx: 0, dy: -1 }, { dx: 0, dy: 1 }, { dx: -1, dy: 0 }, { dx: 1, dy: 0 }];

const MAX_LOOP_DETECTION = Math.max(8, (GRID_SIZE + GRID_SIZE) / 2 | 0);
const WINDOW_SIZE = Math.max(10, GRID_SIZE + GRID_SIZE);
const FILL_POCKET_LIMIT = GRID_SIZE * 4;
const ENDGAME_THRESHOLD = 0;
const NO_PROGRESS_THRESHOLD = 70;
const COMPACT_MODE_MAX_STEPS = 200;

function buildHamilton(snakeSet) {
    const path = [];
    let dir = 1;
    for (let y = 0; y < GRID_SIZE; y++) {
        if (dir > 0) {
            for (let x = 0; x < GRID_SIZE; x++) {
                if (!snakeSet.has(`${x},${y}`)) path.push({ x, y });
            }
        } else {
            for (let x = GRID_SIZE - 1; x >= 0; x--) {
                if (!snakeSet.has(`${x},${y}`)) path.push({ x, y });
            }
        }
        dir = -dir;
    }
    return path;
}

function idxOf(p, ham) {
    return ham.findIndex(q => q.x === p.x && q.y === p.y);
}

function hamNext(p, ham) {
    const i = idxOf(p, ham);
    return i < 0 ? null : ham[(i + 1) % ham.length];
}

function canReachTailFrom(head, body) {
    if (!body || body.length < 2) return true;
    const tail = body[body.length - 1];
    if (head.x === tail.x && head.y === tail.y) return true;
    const blocked = new Set(body.map(p => `${p.x},${p.y}`));
    const vis = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(false));
    const Q = [{ x: head.x, y: head.y }];
    vis[head.y][head.x] = true;
    while (Q.length) {
        const { x, y } = Q.shift();
        if (x === tail.x && y === tail.y) return true;
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis[ny][nx]) continue;
            if (blocked.has(`${nx},${ny}`) && !(nx === tail.x && ny === tail.y)) continue;
            vis[ny][nx] = true;
            Q.push({ x: nx, y: ny });
        }
    }
    return false;
}

function bfsWithAlternatives(sx, sy, gx, gy, allowTail, snake, snakeSet, preferRandom = false) {
    const vis = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(false));
    const prev = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(null));
    let Q = [{ x: sx, y: sy }];
    vis[sy][sx] = true;
    while (Q.length) {
        if (preferRandom) Q.sort(() => Math.random() - 0.5);
        const { x, y } = Q.shift();
        if (x === gx && y === gy) break;
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis[ny][nx]) continue;
            const key = `${nx},${ny}`;
            const isTailStep = allowTail && snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
            if (snakeSet.has(key) && !isTailStep) continue;
            vis[ny][nx] = true;
            prev[ny][nx] = { x, y };
            Q.push({ x: nx, y: ny });
        }
    }
    if (!vis[gy][gx]) return null;
    const path = [];
    for (let cx = gx, cy = gy; !(cx === sx && cy === sy);) {
        path.unshift({ x: cx, y: cy });
        const p = prev[cy][cx];
        if (!p) return null;
        cx = p.x;
        cy = p.y;
    }
    return path;
}

function floodSize(sx, sy, body) {
    const blocked = new Set(body.map(p => `${p.x},${p.y}`));
    blocked.delete(`${sx},${sy}`);
    if (sx < 0 || sx >= GRID_SIZE || sy < 0 || sy >= GRID_SIZE) return 0;
    const vis = new Set();
    const Q = [{ x: sx, y: sy }];
    let cnt = 0;
    while (Q.length) {
        const { x, y } = Q.shift();
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy, key = `${nx},${ny}`;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis.has(key) || blocked.has(key)) continue;
            vis.add(key);
            cnt++;
            Q.push({ x: nx, y: ny });
        }
    }
    return cnt;
}

function detectLoop(lastMoves) {
    if (lastMoves.length < MAX_LOOP_DETECTION) return false;
    const recent = lastMoves.slice(-MAX_LOOP_DETECTION);
    const unique = new Set(recent.map(p => `${p.x},${p.y}`)).size;
    return unique <= MAX_LOOP_DETECTION / 2;
}

function getCurrentDirection(snake) {
    if (snake.length > 1) {
        const dx = snake[0].x - snake[1].x;
        const dy = snake[0].y - snake[1].y;
        if (dx !== 0 || dy !== 0) return { dx: Math.sign(dx), dy: Math.sign(dy) };
    }
    return { dx: 1, dy: 0 };
}

function calculateZigZagPath(snake, snakeSet, fruit, lastMoves) {
    const head = snake[0];
    let lastDx = 0, lastDy = 0;
    if (lastMoves.length) {
        const ph = lastMoves[lastMoves.length - 1];
        lastDx = head.x - ph.x;
        lastDy = head.y - ph.y;
    }
    const moves = [];
    for (const d of DIRS) {
        const nx = head.x + d.dx, ny = head.y + d.dy;
        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
        const key = `${nx},${ny}`;
        const isTailStep = snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
        if (snakeSet.has(key) && !isTailStep) continue;
        const ate = fruit && fruit.x >= 0 && nx === fruit.x && ny === fruit.y;
        const sim = ate ? [{ x: nx, y: ny }, ...snake] : [{ x: nx, y: ny }, ...snake.slice(0, -1)];
        if (!canReachTailFrom({ x: nx, y: ny }, sim)) continue;
        let prio = 0;
        if ((d.dx && lastDy) || (d.dy && lastDx)) prio = 1;
        else if (d.dx === lastDx && d.dy === lastDy) prio = 2;
        else if (d.dx === -lastDx && d.dy === -lastDy) prio = -1;
        moves.push({ x: nx, y: ny, priority: prio });
    }
    if (!moves.length) return null;
    moves.sort((a, b) => b.priority - a.priority);
    return { x: moves[0].x, y: moves[0].y };
}

function getBackToHamilton(head, snake, snakeSet, fruit, ham) {
    const currentIdx = idxOf(head, ham);
    if (currentIdx !== -1) return null;
    let best = null, minDist = Infinity;
    for (const d of DIRS) {
        const nx = head.x + d.dx, ny = head.y + d.dy;
        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
        const isTailStep = snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
        if (snakeSet.has(`${nx},${ny}`) && !isTailStep) continue;
        const sim = (nx === fruit?.x && ny === fruit?.y)
            ? [{ x: nx, y: ny }, ...snake]
            : [{ x: nx, y: ny }, ...snake.slice(0, -1)];
        if (!canReachTailFrom({ x: nx, y: ny }, sim)) continue;
        const idx = idxOf({ x: nx, y: ny }, ham);
        if (idx !== -1) {
            const dist = Math.min(Math.abs(idx - currentIdx), ham.length - Math.abs(idx - currentIdx));
            if (dist < minDist) { minDist = dist; best = { x: nx, y: ny }; }
        }
    }
    return best;
}

function isFruitInPocket(fruit, snakeSet) {
    if (!fruit || fruit.x < 0) return false;
    let blocked = 0;
    for (const d of DIRS) {
        const nx = fruit.x + d.dx, ny = fruit.y + d.dy;
        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) blocked++;
        else if (snakeSet.has(`${nx},${ny}`)) blocked++;
    }
    return blocked >= 3 || blocked >= 2;
}

function fillSmallestPocket(snake, snakeSet) {
    const head = snake[0];
    const freeCells = [];
    const vis = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(false));
    const blocked = new Set(snake.map(p => `${p.x},${p.y}`));
    for (let y = 0; y < GRID_SIZE; y++) {
        for (let x = 0; x < GRID_SIZE; x++) {
            if (vis[y][x] || blocked.has(`${x},${y}`)) continue;
            const pocket = [];
            const Q = [{ x, y }];
            vis[y][x] = true;
            while (Q.length) {
                const { x: cx, y: cy } = Q.shift();
                pocket.push({ x: cx, y: cy });
                for (const d of DIRS) {
                    const nx = cx + d.dx, ny = cy + d.dy;
                    if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis[ny][nx] || blocked.has(`${nx},${ny}`)) continue;
                    vis[ny][nx] = true;
                    Q.push({ x: nx, y: ny });
                }
            }
            freeCells.push(pocket);
        }
    }
    freeCells.sort((a, b) => a.length - b.length);
    for (const pocket of freeCells) {
        if (!pocket.length) continue;
        const target = pocket[0];
        const path = bfsWithAlternatives(head.x, head.y, target.x, target.y, true, snake, snakeSet, true);
        if (path && path.length) {
            const nxt = path[0];
            const sim = [{ x: nxt.x, y: nxt.y }, ...snake.slice(0, -1)];
            if (canReachTailFrom(nxt, sim)) return nxt;
        }
    }
    return null;
}

function getDistancesFromTail(snake) {
    const dmap = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(-1));
    if (snake.length < 2) return dmap;
    const tail = snake[snake.length - 1];
    const Q = [{ x: tail.x, y: tail.y, dist: 0 }];
    dmap[tail.y][tail.x] = 0;
    const blocked = new Set(snake.slice(0, -1).map(p => `${p.x},${p.y}`));
    let idx = 0;
    while (idx < Q.length) {
        const { x, y, dist } = Q[idx++];
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
            if (dmap[ny][nx] >= 0) continue;
            if (blocked.has(`${nx},${ny}`)) continue;
            dmap[ny][nx] = dist + 1;
            Q.push({ x: nx, y: ny, dist: dist + 1 });
        }
    }
    return dmap;
}

function countFreeNeighbors(x, y, body) {
    const blocked = new Set(body.map(p => `${p.x},${p.y}`));
    let count = 0;
    for (const d of DIRS) {
        const nx = x + d.dx, ny = y + d.dy;
        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
        if (blocked.has(`${nx},${ny}`)) continue;
        count++;
    }
    return count;
}

function isFruitAccessible(head, fruit, snake, snakeSet) {
    if (!fruit || fruit.x < 0) return false;
    const vis = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(false));
    const Q = [{ x: head.x, y: head.y }];
    vis[head.y][head.x] = true;
    while (Q.length) {
        const { x, y } = Q.shift();
        if (x === fruit.x && y === fruit.y) return true;
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis[ny][nx]) continue;
            const key = `${nx},${ny}`;
            const isTail = snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
            if (snakeSet.has(key) && !isTail) continue;
            vis[ny][nx] = true;
            Q.push({ x: nx, y: ny });
        }
    }
    return false;
}

function getMinStepsToFruit(head, fruit, snake, snakeSet) {
    if (!fruit || fruit.x < 0) return Infinity;
    const vis = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(false));
    const dist = Array.from({ length: GRID_SIZE }, () => Array(GRID_SIZE).fill(Infinity));
    const Q = [{ x: head.x, y: head.y }];
    vis[head.y][head.x] = true;
    dist[head.y][head.x] = 0;
    while (Q.length) {
        const { x, y } = Q.shift();
        if (x === fruit.x && y === fruit.y) return dist[y][x];
        for (const d of DIRS) {
            const nx = x + d.dx, ny = y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE || vis[ny][nx]) continue;
            const key = `${nx},${ny}`;
            const isTailStep = snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
            if (snakeSet.has(key) && !isTailStep) continue;
            vis[ny][nx] = true;
            dist[ny][nx] = dist[y][x] + 1;
            Q.push({ x: nx, y: ny });
        }
    }
    return Infinity;
}

export function getBotMove(state) {
    const head = state.snake[0];
    const snake = state.snake;
    const snakeSet = new Set(snake.map(p => `${p.x},${p.y}`));
    const fruit = state.food;

    let loopCountAdjust = state.hamLoopCountAdjust ?? 0;
    let loopStreak = state.hamLoopStreak ?? 0;
    let loopDetected = state.hamLoopDetected ?? false;
    let HAM = buildHamilton(snakeSet);
    const freeCells = GRID_SIZE * GRID_SIZE - snake.length;
    const isEndgame = freeCells <= (ENDGAME_THRESHOLD + loopCountAdjust);

    const lastMoves = state.hamLastMoves || [];
    const windowMoves = state.hamWindowMoves || [];

    windowMoves.push(`${head.x},${head.y}`);
    if (windowMoves.length > WINDOW_SIZE) windowMoves.shift();
    state.hamWindowMoves = windowMoves;

    lastMoves.push({ x: head.x, y: head.y });
    if (lastMoves.length > MAX_LOOP_DETECTION) lastMoves.shift();
    state.hamLastMoves = lastMoves;

    const prevFruitDist = state.hamPrevFruitDist ?? Infinity;
    let noProgressMoves = state.hamNoProgressMoves ?? 0;
    let hamMode = state.hamMode ?? false;
    let compactMode = state.hamCompactMode ?? false;
    let compactModeSteps = state.hamCompactModeSteps ?? 0;
    let prevFruitDistVar = prevFruitDist;

    if (fruit && fruit.x >= 0) {
        const d = Math.abs(head.x - fruit.x) + Math.abs(head.y - fruit.y);
        if (d < prevFruitDistVar) { prevFruitDistVar = d; noProgressMoves = 0; }
        else noProgressMoves++;
    } else {
        prevFruitDistVar = Infinity;
        noProgressMoves = 0;
    }
    state.hamPrevFruitDist = prevFruitDistVar;
    state.hamNoProgressMoves = noProgressMoves;

    let currentStrategy = '';
    let result = null;

    if (freeCells <= 1) {
        const nxt = hamNext(head, HAM);
        if (nxt) {
            const isTail = snake.length > 1 && nxt.x === snake[snake.length - 1].x && nxt.y === snake[snake.length - 1].y;
            if (!snakeSet.has(`${nxt.x},${nxt.y}`) || isTail) {
                currentStrategy = "Final Hamilton";
                result = nxt;
            }
        }
    }

    if (!result && freeCells <= 1) {
        const nxt = hamNext(head, HAM);
        if (nxt) {
            const isTail = snake.length > 1 && nxt.x === snake[snake.length - 1].x && nxt.y === snake[snake.length - 1].y;
            if (!snakeSet.has(`${nxt.x},${nxt.y}`) || isTail) {
                result = nxt;
            }
        }
    }

    if (!result) {
        if (!hamMode && freeCells > (ENDGAME_THRESHOLD + loopCountAdjust)) {
            const uniq = new Set(windowMoves).size;
            if (uniq < WINDOW_SIZE / 2) {
                hamMode = true; loopStreak = 0; noProgressMoves = 0;
                currentStrategy = "Forcing Hamilton (Stagnation)";
                loopCountAdjust = Math.min(loopCountAdjust + 1, GRID_SIZE * 2);
            }
        }

        if (!hamMode && noProgressMoves >= NO_PROGRESS_THRESHOLD) {
            hamMode = true; loopStreak = 0; noProgressMoves = 0;
            currentStrategy = "Forcing Hamilton (No progress)";
            loopCountAdjust = Math.min(loopCountAdjust + 1, GRID_SIZE * 2);
        }

        if (isEndgame) {
            const back = getBackToHamilton(head, snake, snakeSet, fruit, HAM);
            if (back) { currentStrategy = "Returning to Hamilton"; result = back; }
        }

        if (!result && isEndgame) {
            const nxt = hamNext(head, HAM);
            if (nxt) {
                const key = `${nxt.x},${nxt.y}`;
                const isTailStep = snake.length > 1 && nxt.x === snake[snake.length - 1].x && nxt.y === snake[snake.length - 1].y;
                const sim = (nxt.x === fruit?.x && nxt.y === fruit?.y)
                    ? [{ x: nxt.x, y: nxt.y }, ...snake]
                    : [{ x: nxt.x, y: nxt.y }, ...snake.slice(0, -1)];
                if ((!snakeSet.has(key) || isTailStep) && canReachTailFrom(nxt, sim)) {
                    currentStrategy = "Endgame Hamilton"; result = nxt;
                }
            }
        }

        if (!result && hamMode) {
            const nxt = hamNext(head, HAM);
            if (nxt) {
                const key = `${nxt.x},${nxt.y}`;
                const isTailStep = snake.length > 1 && nxt.x === snake[snake.length - 1].x && nxt.y === snake[snake.length - 1].y;
                const sim = (nxt.x === fruit?.x && nxt.y === fruit?.y)
                    ? [{ x: nxt.x, y: nxt.y }, ...snake]
                    : [{ x: nxt.x, y: nxt.y }, ...snake.slice(0, -1)];
                if ((!snakeSet.has(key) || isTailStep) && canReachTailFrom(nxt, sim)) {
                    currentStrategy = "Hamilton cycle";
                    result = nxt;
                }
            }
            if (!result) hamMode = false;
        }

        if (!result) {
            loopDetected = detectLoop(lastMoves);
            loopStreak = loopDetected ? loopStreak + 1 : 0;
            if (loopDetected && !hamMode) {
                hamMode = true;
                loopStreak = 0;
                currentStrategy = "Forcing Hamilton (Immediate Loop)";
                loopCountAdjust = Math.min(loopCountAdjust + 1, GRID_SIZE * 2);
            }

            if (loopDetected && snake.length >= 2) {
                if (freeCells <= FILL_POCKET_LIMIT) {
                    const fillMove = fillSmallestPocket(snake, snakeSet);
                    if (fillMove) { currentStrategy = "Filling smallest pocket"; result = fillMove; }
                }
                if (!result) {
                    const dmap = getDistancesFromTail(snake);
                    let best = null, bestDist = -1;
                    for (const d of DIRS) {
                        const nx = head.x + d.dx, ny = head.y + d.dy;
                        if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
                        const isTailStep = nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
                        if (snakeSet.has(`${nx},${ny}`) && !isTailStep) continue;
                        const sim = (nx === fruit?.x && ny === fruit?.y)
                            ? [{ x: nx, y: ny }, ...snake]
                            : [{ x: nx, y: ny }, ...snake.slice(0, -1)];
                        if (!canReachTailFrom({ x: nx, y: ny }, sim)) continue;
                        const dist = dmap[ny][nx];
                        if (dist > bestDist) { bestDist = dist; best = { x: nx, y: ny }; }
                    }
                    if (best) { currentStrategy = "Loop break (Longest)"; result = best; }
                }
            }
        }

        if (!result) {
            const fruitAcc = isFruitAccessible(head, fruit, snake, snakeSet);
            if (fruitAcc && freeCells > 15) {
                let choices = [], minD = Infinity;
                for (const d of DIRS) {
                    const nx = head.x + d.dx, ny = head.y + d.dy;
                    if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
                    const isTailStep = nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
                    if (snakeSet.has(`${nx},${ny}`) && !isTailStep) continue;
                    const nd = Math.abs(nx - fruit.x) + Math.abs(ny - fruit.y);
                    if (nd > minD) continue;
                    const sim = (nx === fruit.x && ny === fruit.y)
                        ? [{ x: nx, y: ny }, ...snake]
                        : [{ x: nx, y: ny }, ...snake.slice(0, -1)];
                    if (!canReachTailFrom({ x: nx, y: ny }, sim)) continue;
                    if (nd < minD) { minD = nd; choices = [{ x: nx, y: ny }]; }
                    else if (nd === minD) { choices.push({ x: nx, y: ny }); }
                }
                if (choices.length) { currentStrategy = "Greedy to fruit"; result = choices[(Math.random() * choices.length) | 0]; }
            }
        }

        if (!result) {
            const inPocket = isFruitInPocket(fruit, snakeSet);
            if (!compactMode && (inPocket || loopDetected)) {
                compactMode = true; compactModeSteps = 0;
            }
            if (compactMode) {
                if (compactModeSteps >= COMPACT_MODE_MAX_STEPS) {
                    compactMode = false; compactModeSteps = 0;
                } else {
                    const zig = calculateZigZagPath(snake, snakeSet, fruit, lastMoves);
                    if (zig) { compactModeSteps++; currentStrategy = "Compact zig-zag"; result = zig; }
                    else { compactMode = false; }
                }
            }
        }

        if (!result) {
            const fruitAcc = isFruitAccessible(head, fruit, snake, snakeSet);
            if (fruitAcc && freeCells > 1) {
                const path = bfsWithAlternatives(head.x, head.y, fruit.x, fruit.y, false, snake, snakeSet, loopDetected);
                if (path && path.length) {
                    const nxt = path[0];
                    const sim = (nxt.x === fruit.x && nxt.y === fruit.y)
                        ? [{ x: nxt.x, y: nxt.y }, ...snake]
                        : [{ x: nxt.x, y: nxt.y }, ...snake.slice(0, -1)];
                    if (canReachTailFrom(nxt, sim)) { currentStrategy = "BFS to fruit"; result = nxt; }
                }
            }
        }

        if (!result) {
            let bestScore = -Infinity, bestMoves = [];
            const tailPos = snake.length > 1 ? snake[snake.length - 1] : null;
            const randomFactor = loopDetected ? Math.random() * 5 : 0;
            const avoidFactor = loopDetected ? 0.5 : 1;
            const currentDir = getCurrentDirection(snake);
            for (const d of DIRS) {
                const nx = head.x + d.dx, ny = head.y + d.dy;
                if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
                const isTailStep = nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
                if (snakeSet.has(`${nx},${ny}`) && !isTailStep) continue;
                const sim = (nx === fruit?.x && ny === fruit?.y)
                    ? [{ x: nx, y: ny }, ...snake]
                    : [{ x: nx, y: ny }, ...snake.slice(0, -1)];
                if (!canReachTailFrom({ x: nx, y: ny }, sim)) continue;
                const freeAfter = floodSize(nx, ny, sim);
                if (freeAfter < GRID_SIZE * GRID_SIZE - sim.length) continue;
                const neighborFreedom = countFreeNeighbors(nx, ny, sim);
                const isTurn = d.dx !== currentDir.dx || d.dy !== currentDir.dy;
                let score = 0;
                if (fruit && fruit.x >= 0 && freeCells > Math.max(6, GRID_SIZE - 2)) {
                    score += (GRID_SIZE + GRID_SIZE - (Math.abs(nx - fruit.x) + Math.abs(ny - fruit.y))) * 2 * avoidFactor;
                }
                if (isEndgame && tailPos && nx === tailPos.x && ny === tailPos.y) score += 10000;
                score += neighborFreedom * 3;
                if (!isEndgame && neighborFreedom <= 1) score -= 6;
                score += isTurn ? -0.5 : 1.5;
                score += Math.min(nx, ny, GRID_SIZE - 1 - nx, GRID_SIZE - 1 - ny);
                score += randomFactor;
                score += freeAfter * 2;
                if (score > bestScore) { bestScore = score; bestMoves = [{ x: nx, y: ny }]; }
                else if (score === bestScore) { bestMoves.push({ x: nx, y: ny }); }
            }
            if (bestMoves.length) {
                currentStrategy = "Heuristic";
                result = bestMoves[(Math.random() * bestMoves.length) | 0];
            }
        }

        if (!result) {
            const tail = snake.length > 1 ? snake[snake.length - 1] : head;
            const path = bfsWithAlternatives(head.x, head.y, tail.x, tail.y, true, snake, snakeSet, loopDetected);
            if (path && path.length) {
                const nxt = path[0];
                const sim = (nxt.x === fruit?.x && nxt.y === fruit?.y)
                    ? [{ x: nxt.x, y: nxt.y }, ...snake]
                    : [{ x: nxt.x, y: nxt.y }, ...snake.slice(0, -1)];
                if (canReachTailFrom(nxt, sim)) { currentStrategy = "BFS to tail"; result = nxt; }
            }
        }
    }

    if (!result) {
        currentStrategy = "No safe move!";
        const safeMoves = [];
        for (const d of DIRS) {
            const nx = head.x + d.dx, ny = head.y + d.dy;
            if (nx < 0 || nx >= GRID_SIZE || ny < 0 || ny >= GRID_SIZE) continue;
            const isTailStep = snake.length > 1 && nx === snake[snake.length - 1].x && ny === snake[snake.length - 1].y;
            if (snakeSet.has(`${nx},${ny}`) && !isTailStep) continue;
            safeMoves.push({ x: nx, y: ny });
        }
        if (safeMoves.length) {
            result = safeMoves[(Math.random() * safeMoves.length) | 0];
        }
    }

    if (currentStrategy !== state.hamCurrentStrategy) {
        const freePct = (freeCells / (GRID_SIZE * GRID_SIZE) * 100).toFixed(1);
        const hamTag = hamMode ? ' [HAM]' : '';
        const loopTag = loopDetected ? ' [LOOP]' : '';
        const compactTag = compactMode ? ' [COMPACT]' : '';
        logImportant('STRATEGY', `${currentStrategy}${hamTag}${loopTag}${compactTag} | free: ${freeCells} (${freePct}%) | len: ${snake.length}`);
    }

    if (result && fruit && fruit.x >= 0 && result.x === fruit.x && result.y === fruit.y) {
        loopCountAdjust = Math.max(0, loopCountAdjust - GRID_SIZE);
    }

    state.hamMode = hamMode;
    state.hamCompactMode = compactMode;
    state.hamCompactModeSteps = compactModeSteps;
    state.hamLoopDetected = loopDetected;
    state.hamLoopStreak = loopStreak;
    state.hamCurrentStrategy = currentStrategy;
    state.hamLoopCountAdjust = loopCountAdjust;

    if (result) {
        state.nextDx = result.x - head.x;
        state.nextDy = result.y - head.y;
    } else {
        state.gameActive = false;
        state.deathReason = 'Nessuna mossa disponibile';
    }
}
