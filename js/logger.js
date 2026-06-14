let logBuffer = [];
let lastEmergencyLog = 0;

export function getLogBuffer() {
    return logBuffer;
}

export function logImportant(event, data = null) {
    const timestamp = new Date().toLocaleTimeString();
    const prefix = `[${timestamp}]`;
    let line;

    switch (event) {
        case 'STRATEGY_CHANGE':
            line = `${prefix} 🎯 ${data}`;
            break;
        case 'EMERGENCY':
            line = `${prefix} ⚠️ EMERGENZA: ${data}`;
            break;
        case 'FOOD_PATH':
            return;
        case 'TAIL_FOLLOW':
            line = `${prefix} 🐍 ${data}`;
            break;
        case 'STATUS':
            line = `${prefix} 📊 ${data}`;
            break;
        case 'DEATH':
            line = `${prefix} 💀 ${data}`;
            break;
        default:
            line = data ? `${prefix} ${event}: ${data}` : `${prefix} ${event}`;
    }

    console.log(line);

    if (logBuffer.length >= 5000) {
        logBuffer.shift();
    }
    logBuffer.push(line);
    return line;
}

export function shouldLogEmergency(frameCount) {
    if (frameCount - lastEmergencyLog > 50) {
        lastEmergencyLog = frameCount;
        return true;
    }
    return false;
}

export function appendToLogFile() {
    try {
        const content = logBuffer.join('\n');
        const blob = new Blob([content], { type: 'text/plain;charset=utf-8' });
        const url = URL.createObjectURL(blob);
        const a = document.createElement('a');
        a.href = url;
        a.download = 'snake-log.txt';
        a.style.display = 'none';
        document.body.appendChild(a);
        a.click();
        document.body.removeChild(a);
        URL.revokeObjectURL(url);
    } catch (e) {
        console.error('Errore download log:', e);
        if (e.stack) console.error(e.stack);
    }
}

export function clearLogBuffer() {
    logBuffer = [];
    lastEmergencyLog = 0;
}
