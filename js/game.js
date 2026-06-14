import { GRID_SIZE, CELL_SIZE, TOTAL_CELLS, BASE_DELAY, STARVATION_LIMIT } from './constants.js';
import { logImportant, appendToLogFile, getLogBuffer, clearLogBuffer } from './logger.js';
import { buildObstacleSet } from './grid.js';
import { createInitialState } from './state.js';
import { getBotMove } from './bot.js';

const canvas = document.getElementById('snakeGame');
const ctx = canvas.getContext('2d');
const scoreElement = document.getElementById('score');
const gameOverScreen = document.getElementById('gameOver');
const deathReasonTxt = document.getElementById('deathReason');
const deathAnalysis = document.getElementById('deathAnalysis');
const botStatus = document.getElementById('bot-status');
const speedTooltip = document.getElementById('speed-tooltip');
const debugStats = document.getElementById('debug-stats');

canvas.width = GRID_SIZE * CELL_SIZE;
canvas.height = GRID_SIZE * CELL_SIZE;

let state = null;

function getStarvationLimit() {
    const freeCells = TOTAL_CELLS - (state?.snake.length ?? 0);
    if (freeCells <= 200) {
        return STARVATION_LIMIT + (200 - freeCells) * 5;
    }
    return STARVATION_LIMIT;
}

function clearCanvas() {
    ctx.fillStyle = 'black';
    ctx.fillRect(0, 0, canvas.width, canvas.height);
}

function drawSnake() {
    const len = state.snake.length;
    state.snake.forEach((part, index) => {
        const t = len <= 1 ? 0 : index / (len - 1);
        const r = Math.round(76 + (30 - 76) * t);
        const g = Math.round(175 + (45 - 175) * t);
        const b = Math.round(80 + (32 - 80) * t);
        ctx.fillStyle = `rgb(${r},${g},${b})`;
        ctx.fillRect(part.x * CELL_SIZE, part.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
    });

    const head = state.snake[0];
    const cx = head.x * CELL_SIZE + CELL_SIZE / 2;
    const cy = head.y * CELL_SIZE + CELL_SIZE / 2;
    const eyeR = CELL_SIZE / 6;
    const eyeOff = CELL_SIZE / 4;
    ctx.fillStyle = '#fff';
    const dx = state.dx, dy = state.dy;
    if (dy === -1) {
        ctx.beginPath(); ctx.arc(cx - eyeOff, cy - eyeOff * 0.7, eyeR, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(cx + eyeOff, cy - eyeOff * 0.7, eyeR, 0, Math.PI * 2); ctx.fill();
    } else if (dy === 1) {
        ctx.beginPath(); ctx.arc(cx - eyeOff, cy + eyeOff * 0.7, eyeR, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(cx + eyeOff, cy + eyeOff * 0.7, eyeR, 0, Math.PI * 2); ctx.fill();
    } else if (dx === -1) {
        ctx.beginPath(); ctx.arc(cx - eyeOff * 0.7, cy - eyeOff, eyeR, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(cx - eyeOff * 0.7, cy + eyeOff, eyeR, 0, Math.PI * 2); ctx.fill();
    } else if (dx === 1) {
        ctx.beginPath(); ctx.arc(cx + eyeOff * 0.7, cy - eyeOff, eyeR, 0, Math.PI * 2); ctx.fill();
        ctx.beginPath(); ctx.arc(cx + eyeOff * 0.7, cy + eyeOff, eyeR, 0, Math.PI * 2); ctx.fill();
    }
}

function drawFood() {
    ctx.fillStyle = 'red';
    ctx.fillRect(state.food.x * CELL_SIZE, state.food.y * CELL_SIZE, CELL_SIZE, CELL_SIZE);
}

function createFood() {
    const obstacleSet = buildObstacleSet(state.snake);
    let attempts = 0;
    do {
        state.food = {
            x: Math.floor(Math.random() * GRID_SIZE),
            y: Math.floor(Math.random() * GRID_SIZE)
        };
        attempts++;
        if (attempts > 1000) {
            for (let y = 0; y < GRID_SIZE; y++) {
                for (let x = 0; x < GRID_SIZE; x++) {
                    if (!obstacleSet.has(`${x},${y}`)) {
                        state.food = { x, y };
                        return;
                    }
                }
            }
            break;
        }
    } while (obstacleSet.has(`${state.food.x},${state.food.y}`));
}

function checkCollision() {
    const head = state.snake[0];
    if (head.x < 0 || head.x >= GRID_SIZE || head.y < 0 || head.y >= GRID_SIZE) {
        gameOver('Collisione con il bordo');
        return true;
    }
    for (let i = 1; i < state.snake.length; i++) {
        if (state.snake[i].x === head.x && state.snake[i].y === head.y) {
            gameOver('Collisione con il proprio corpo');
            return true;
        }
    }
    return false;
}

function recordMove() {
    const head = state.snake[0];
    state.moveHistory.push({
        frame: state.frameCount++,
        score: state.score,
        headPos: { x: head.x, y: head.y },
        direction: { dx: state.dx, dy: state.dy },
        snakeLength: state.snake.length,
        foodPos: { x: state.food.x, y: state.food.y },
        isEmergency: state.botEnabled && state.botStats.lastStrategyChange === 'emergency'
    });
    while (state.moveHistory.length > 100) {
        state.moveHistory.shift();
    }
}

function updateDebugStats() {
    if (!state.gameActive) return;
    const head = state.snake[0];
    const mode = state.botEnabled
        ? (state.botStats.consecutiveEmergency > 100 ? 'TAIL'
            : (state.botStats.lastStrategyChange === 'emergency' ? 'EMERG' : 'FOOD'))
        : 'OFF';
    debugStats.innerHTML = `🐍 ${state.snake.length} | 🍎 (${state.food.x},${state.food.y}) | 🧠 ${mode} | 🚨 ${state.botStats.emergencyMoves} | 🧩 ${state.botStats.tailFollowMoves}`;
}

function advanceSnake() {
    state.dx = state.nextDx;
    state.dy = state.nextDy;

    recordMove();

    const head = { x: state.snake[0].x + state.dx, y: state.snake[0].y + state.dy };
    state.snake.unshift(head);

    const ateFood = (head.x === state.food.x && head.y === state.food.y);
    if (ateFood) {
        state.score += 10;
        scoreElement.innerHTML = 'Punteggio: ' + state.score;
        createFood();
        state.lastMealFrame = state.frameCount;
        state.botStats.consecutiveEmergency = Math.max(0, state.botStats.consecutiveEmergency - 10);
    } else {
        state.snake.pop();
    }

    checkCollision();
    updateDebugStats();
}

function analyzeDeath(reason) {
    console.log('\n' + '='.repeat(60));
    console.log('💀 ANALISI MORTE SERPENTE AI 💀');
    console.log('='.repeat(60));
    console.log(`📌 Motivo: ${reason}`);
    console.log(`📏 Lunghezza: ${state.snake.length}`);
    console.log(`🎯 Punteggio: ${state.score}`);
    console.log(`📊 Statistiche Bot:`);
    console.log(`   - Mosse di emergenza: ${state.botStats.emergencyMoves}`);
    console.log(`   - Mosse sicure verso cibo: ${state.botStats.safeMovesToFood}`);
    console.log(`   - Trappole evitate: ${state.botStats.trappedMoves}`);
    console.log(`   - Mosse inseguimento coda: ${state.botStats.tailFollowMoves}`);
    console.log(`   - Ultima strategia: ${state.botStats.lastStrategyChange || 'nessuna'}`);

    if (state.botStats.survivalScoreHistory.length > 0) {
        const avgScore = state.botStats.survivalScoreHistory.reduce((a, b) => a + b, 0) / state.botStats.survivalScoreHistory.length;
        console.log(`   - Media spazio max (ultime 100): ${avgScore.toFixed(2)}`);
    }

    console.log(`\n📜 ULTIME 20 MOSSE (delle ${state.moveHistory.length} registrate):`);
    console.log('-'.repeat(60));

    const lastMoves = state.moveHistory.slice(-20);
    lastMoves.forEach((move, idx) => {
        const emergencyMark = move.isEmergency ? '⚠️' : '  ';
        console.log(`${emergencyMark} [${move.frame}] Head:(${move.headPos.x},${move.headPos.y}) → Dir:(${move.direction.dx},${move.direction.dy}) | Food:(${move.foodPos.x},${move.foodPos.y}) | Len:${move.snakeLength}`);
    });

    console.log('\n🔍 ANALISI PATTERN:');
    const directions = lastMoves.map(m => `${m.direction.dx},${m.direction.dy}`);
    const uniqueDirs = [...new Set(directions)];
    console.log(`   - Direzioni usate: ${uniqueDirs.join(', ')}`);

    const emergencyCount = lastMoves.filter(m => m.isEmergency).length;
    if (emergencyCount > 15) {
        console.log(`   ⚠️ CRITICO: ${emergencyCount}/20 mosse erano di emergenza - Bot in sofferenza!`);
    }

    const headPositions = lastMoves.map(m => `(${m.headPos.x},${m.headPos.y})`);
    console.log(`   - Posizioni testa: ${headPositions.join(' → ')}`);

    console.log('\n' + '='.repeat(60));
}

function gameOver(reason) {
    if (!state.gameActive) return;

    state.gameActive = false;
    deathReasonTxt.innerText = reason;

    analyzeDeath(reason);

    const framesHungry = state.frameCount - state.lastMealFrame;
    const gridFill = state.snake.length / TOTAL_CELLS;
    const avgSurvivalScore = state.botStats.survivalScoreHistory.length > 0
        ? (state.botStats.survivalScoreHistory.reduce((a, b) => a + b, 0) / state.botStats.survivalScoreHistory.length).toFixed(1)
        : 'N/A';

    deathAnalysis.innerHTML = `
        <div style="text-align: left; font-size: 12px; margin-top: 10px;">
            <strong>📊 Statistiche:</strong><br>
            Lunghezza: ${state.snake.length}<br>
            Punteggio: ${state.score}<br>
            Riempimento griglia: ${(gridFill * 100).toFixed(1)}%<br>
            Mosse emergenza: ${state.botStats.emergencyMoves}<br>
            Inseguimento coda: ${state.botStats.tailFollowMoves}<br>
            Trappole evitate: ${state.botStats.trappedMoves}<br>
            Media spazio max: ${avgSurvivalScore}<br>
            Frame senza mangiare: ${framesHungry}<br>
            Oscillazioni strategia: ${state.oscillationCount}<br>
            Ultime 20 mosse: ${state.moveHistory.slice(-20).filter(m => m.isEmergency).length} erano di emergenza
        </div>
    `;

    gameOverScreen.style.display = 'block';

    const lastRejection = state.botStats.lastFoodRejection
        ? ` | Ultimo rigetto: ${state.botStats.lastFoodRejection.reason}(${state.botStats.lastFoodRejection.detail})`
        : '';
    logImportant('DEATH', `${reason} | Lunghezza: ${state.snake.length} | Punteggio: ${state.score} | Emergency: ${state.botStats.emergencyMoves} | Fame: ${framesHungry} frame | Oscillazioni: ${state.oscillationCount}${lastRejection}`);
    appendToLogFile();
    deathAnalysis.innerHTML += `<details style="margin-top:8px;font-size:10px;text-align:left;"><summary>📄 Log completo</summary><pre style="max-height:200px;overflow:auto;white-space:pre-wrap;">${getLogBuffer().join('\n')}</pre></details>`;
}

export function changeSpeed(direction) {
    if (!state.gameActive) return;
    if (direction === 1) state.speedMultiplier *= 2;
    else {
        state.speedMultiplier /= 2;
        if (state.speedMultiplier < 0.5) state.speedMultiplier = 0.5;
    }
    speedTooltip.innerText = `Velocità: ${state.speedMultiplier.toFixed(1)}x`;
    state.currentDelay = BASE_DELAY / state.speedMultiplier;
}

function main() {
    if (state.gameActive) {
        if (state.botEnabled) {
            try {
                getBotMove(state);
            } catch (e) {
                console.error('Errore in getBotMove:', e);
                if (e.stack) console.error(e.stack);
                state.deathReason = 'Errore bot: ' + e.message;
                state.gameActive = false;
            }
            if (!state.gameActive) {
                gameOver(state.deathReason || 'Nessuna mossa disponibile');
                return;
            }
        }
        if (!state.gameActive) return;
        setTimeout(function onTick() {
            try {
                const tickStart = performance.now();

                const now = performance.now();
                if (now - state.lastTickTime > 5000 && state.lastTickTime > 0) {
                    console.error(`WATCHDOG: ${Math.round(now - state.lastTickTime)}ms senza tick!`);
                    console.trace();
                }
                state.lastTickTime = now;

                clearCanvas();
                drawFood();
                advanceSnake();
                drawSnake();

                const tickDuration = performance.now() - tickStart;
                if (tickDuration > 100) {
                    console.warn(`⚠️ Frame lento: ${Math.round(tickDuration)}ms (delay: ${state.currentDelay}ms)`);
                }

                if (state.botEnabled && state.gameActive) {
                    const framesHungry = state.frameCount - state.lastMealFrame;
                    const starvationLimit = getStarvationLimit();
                    if (framesHungry > 0 && framesHungry % 200 === 0 && framesHungry <= starvationLimit) {
                        const lastRejection = state.botStats.lastFoodRejection
                            ? ` | rigetto: ${state.botStats.lastFoodRejection.reason}`
                            : '';
                        const avgScore = state.botStats.survivalScoreHistory.length > 0
                            ? ` | spazio max medio: ${(state.botStats.survivalScoreHistory.reduce((a, b) => a + b, 0) / state.botStats.survivalScoreHistory.length).toFixed(1)}`
                            : '';
                        const gridFill = (state.snake.length / TOTAL_CELLS * 100).toFixed(1);
                        logImportant('STATUS', `Frame ${state.frameCount}, fame da ${framesHungry}/${starvationLimit} mosse, emergenze: ${state.botStats.emergencyMoves}, code: ${state.botStats.tailFollowMoves}, oscillazioni: ${state.oscillationCount} | griglia: ${gridFill}%${lastRejection}${avgScore}`);
                    }
                    if (framesHungry > starvationLimit) {
                        gameOver('Troppo tempo senza mangiare');
                    }
                }
            } catch (e) {
                console.error('Errore nel loop:', e);
                if (e.stack) console.error(e.stack);
                state.deathReason = 'Errore loop: ' + e.message;
                gameOver(state.deathReason);
            }
            main();
        }, state.currentDelay);
    }
}

export function initGame() {
    state = createInitialState();
    clearLogBuffer();

    logImportant('GAME_START', 'Inizializzazione nuova partita');
    scoreElement.innerHTML = 'Punteggio: ' + state.score;
    gameOverScreen.style.display = 'none';
    createFood();
    updateDebugStats();
}

export function restartGame() {
    initGame();
    main();
}

export function getState() {
    return state;
}

export { main };

export function toggleBot() {
    state.botEnabled = !state.botEnabled;
    botStatus.innerText = state.botEnabled
        ? 'Bot: ATTIVO (versione potenziata)'
        : 'Bot: DISATTIVATO (Premi \'B\' per attivare)';
    botStatus.style.color = state.botEnabled ? '#4CAF50' : '#ffeb3b';
    logImportant('BOT_TOGGLE', state.botEnabled ? 'Attivato' : 'Disattivato');
}
