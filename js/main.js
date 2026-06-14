import { initGame, restartGame, changeSpeed, toggleBot, getState, main } from './game.js';
import { appendToLogFile } from './logger.js';

document.addEventListener('DOMContentLoaded', () => {
    document.getElementById('btn-speed-down').addEventListener('click', () => changeSpeed(-1));
    document.getElementById('btn-speed-up').addEventListener('click', () => changeSpeed(1));
    document.getElementById('btn-save-log').addEventListener('click', appendToLogFile);

    window.addEventListener('keydown', (e) => {
        const state = getState();

        if (e.key === 'Escape') {
            if (!state || !state.gameActive) {
                restartGame();
            }
            return;
        }

        if (e.key === 'b' || e.key === 'B') {
            toggleBot();
            return;
        }

        if (e.key === 'l' || e.key === 'L') {
            appendToLogFile();
            return;
        }

        if (['ArrowUp', 'ArrowDown', 'ArrowLeft', 'ArrowRight'].includes(e.key)) {
            e.preventDefault();
        }

        if (state && state.botEnabled) return;

        if (e.code === 'ArrowLeft' && (!state || state.dx !== 1)) { state.nextDx = -1; state.nextDy = 0; }
        if (e.code === 'ArrowUp' && (!state || state.dy !== 1)) { state.nextDx = 0; state.nextDy = -1; }
        if (e.code === 'ArrowRight' && (!state || state.dx !== -1)) { state.nextDx = 1; state.nextDy = 0; }
        if (e.code === 'ArrowDown' && (!state || state.dy !== -1)) { state.nextDx = 0; state.nextDy = 1; }
    });

    initGame();
    main();
});
