# Piano di Implementazione: A* Strategy, Audit System & Headless Mode

**Data:** 2026-02-20  
**Stato:** In Implementazione

## Obiettivi

1. **Strategia A***: Implementare un algoritmo di pathfinding più efficiente con controllo di sicurezza
2. **Sistema di Audit**: Registrare tutte le esecuzioni in formato JSONL per analisi
3. **Modalità Headless**: Permettere esecuzioni batch ad alta velocità senza interfaccia grafica
4. **Metriche Avanzate**: Tracciare tempo medio per mossa e altre statistiche

---

## 1. Sistema di Audit (`audit_logger.py`)

### Obiettivo
Registrare i dati storici delle esecuzioni per analisi comparative in `logs/audit.jsonl`.

### Struttura Record JSONL
```json
{
  "timestamp": "2026-02-20T15:30:00.000Z",
  "strategy": "ASTAR",
  "moves": 245,
  "score": 42,
  "max_tiles": 1200,
  "avg_time_per_move": 0.00123,
  "result": "COLLISION_SELF",
  "grid_size": "40x30"
}
```

### Campi
- `timestamp`: Data e ora dell'esecuzione (ISO 8601)
- `strategy`: Strategia utilizzata (GREEDY, BFS, SAFE_BFS, ASTAR)
- `moves`: Numero totale di mosse effettuate
- `score`: Lunghezza finale del serpente
- `max_tiles`: Numero totale di celle nella griglia
- `avg_time_per_move`: Tempo medio di calcolo per mossa (secondi)
- `result`: Esito (WIN, COLLISION_WALL, COLLISION_SELF)
- `grid_size`: Dimensioni griglia (es. "40x30")

---

## 2. Potenziamento del Bot (`bot.py`)

### 2.1 Strategia A*
- **Algoritmo**: A* con Priority Queue (`heapq`)
- **Euristica**: Distanza di Manhattan
- **Costo**: Numero di passi effettuati (g-cost)

### 2.2 Safe Path Check
Per evitare che il serpente si chiuda in un vicolo cieco:
1. Calcolare percorso A* verso la mela
2. Simulare l'arrivo alla mela
3. Verificare se esiste percorso (BFS) verso la coda futura
4. Se la coda non è raggiungibile → il percorso è pericoloso
5. Fallback: muoversi verso lo spazio più ampio o inseguire la coda

### 2.3 Metriche Temporali
- Utilizzare `time.perf_counter()` per misurare il tempo di ogni mossa
- Mantenere una lista dei tempi per calcolare la media

---

## 3. Supporto Headless (`game.py`)

### Modifiche
- Parametro `headless: bool` nel costruttore
- In `init_display()`: Se headless, usare `SDL_VIDEODRIVER=dummy`
- In `draw()`: Se headless, skip rendering

---

## 4. CLI e Batch Execution (`main.py`)

### Nuovi Argomenti CLI
| Argomento | Descrizione |
|-----------|-------------|
| `--headless` | Modalità senza interfaccia grafica |
| `--runs N` | Numero di partite da eseguire |
| `--astar` | Imposta A* come strategia |

### Logica Batch
- Se `runs > 1` o `headless`: no `clock.tick()` → massima velocità
- Raccogliere statistiche per ogni partita
- Summary finale:
  - Win Rate (%)
  - Score Medio
  - Tempo Medio per Mossa
  - Max Score raggiunto

---

## 5. Risultati Attesi

### Confronto Strategie
| Strategia | Win Rate Atteso | Tempo/Mossa |
|-----------|-----------------|-------------|
| GREEDY | < 5% | Molto basso |
| BFS | ~20% | Basso |
| SAFE_BFS | ~40% | Medio |
| ASTAR + Safe | ~60%+ | Medio-Alto |

---

## 6. File da Modificare/Creare

1. **NUOVO**: `audit_logger.py`
2. **MODIFICA**: `bot.py` (A* + Safe Path + Metrics)
3. **MODIFICA**: `game.py` (Headless support)
4. **MODIFICA**: `main.py` (CLI + Batch + Audit integration)

---

## 7. Testing

1. Eseguire 100 round con SAFE_BFS in headless
2. Eseguire 100 round con ASTAR in headless
3. Confrontare Win Rate e statistiche dal file `logs/audit.jsonl`
4. Verificare che A* non si chiuda in vicoli ciechi
