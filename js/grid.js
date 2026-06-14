export function countReachableCells(startX, startY, obstacleSet, gridSize) {
    let count = 0;
    let queue = [{ x: startX, y: startY }];
    let visited = new Set();
    visited.add(`${startX},${startY}`);

    while (queue.length > 0) {
        let curr = queue.shift();
        count++;

        const neighbors = [
            { x: curr.x + 1, y: curr.y },
            { x: curr.x - 1, y: curr.y },
            { x: curr.x, y: curr.y + 1 },
            { x: curr.x, y: curr.y - 1 }
        ];

        for (let n of neighbors) {
            const key = `${n.x},${n.y}`;
            if (n.x >= 0 && n.x < gridSize && n.y >= 0 && n.y < gridSize
                && !obstacleSet.has(key) && !visited.has(key)) {
                visited.add(key);
                queue.push(n);
            }
        }
    }
    return count;
}

export function buildObstacleSet(snake, tailAsFree = false) {
    const set = new Set(snake.map(p => `${p.x},${p.y}`));
    if (tailAsFree && snake.length > 0) {
        const tail = snake[snake.length - 1];
        set.delete(`${tail.x},${tail.y}`);
    }
    return set;
}

export function maintainsGlobalConnectivity(nextHead, snake, food, gridSize, threshold = 0.95) {
    let virtualSnake = snake.map(p => ({ x: p.x, y: p.y }));
    virtualSnake.unshift({ x: nextHead.x, y: nextHead.y });
    const eatingFood = nextHead.x === food.x && nextHead.y === food.y;
    if (!eatingFood) virtualSnake.pop();

    const obstacleSet = buildObstacleSet(virtualSnake);

    let freeCells = 0;
    for (let y = 0; y < gridSize; y++) {
        for (let x = 0; x < gridSize; x++) {
            if (!obstacleSet.has(`${x},${y}`)) freeCells++;
        }
    }
    if (freeCells === 0) return true;

    const reachable = countReachableCells(nextHead.x, nextHead.y, obstacleSet, gridSize);
    return { ok: reachable >= freeCells * threshold, freeCells, reachable, ratio: reachable / freeCells };
}
