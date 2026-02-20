# Piano di Ottimizzazione: Performance Headless e Parallelizzazione

**Data:** 2026-02-20  
**Stato:** In Implementazione  
**Target Processori:** 8 core fisici  
**Target Prestazionale:** >5x incremento velocità batch execution

---

## Obiettivi

1. Ridurre drasticamente i tempi di esecuzione delle simulazioni batch in modalità headless
2. Ottimizzare le strutture dati per operazioni O(1)
3. Sfruttare il parallelismo multi-core (8 processi)
4. Ottimizzare l'algoritmo di spawn e pathfinding

---

## 1. Ottimizzazione delle Strutture Dati (Core)

### 1.1 `snake.py` - Movimento O(1)

**Problema Attuale:**
- `self._body: List` utilizza `insert(0, item)` che è O(n)
- Il rallentamento aumenta progressivamente con la lunghezza del serpente

**Soluzione:**
- Sostituire `List` con `collections.deque`
- `deque.appendleft()` e `deque.pop()` sono operazioni O(1)

**Modifiche:**
```python
from collections import deque

class Snake:
    def __init__(self, ...):
        self._body: deque[Tuple[int, int]] = deque()
        
    def move(self) -> Tuple[int, int]:
        self._body.appendleft(new_head)
        if not self._grow_pending:
            self._body.pop()
```

### 1.2 `game.py` - Caching degli Ostacoli O(1)

**Problema Attuale:**
- `get_occupied_tiles()` crea un nuovo set dalla lista ogni volta (O(n))
- Chiamato molteplici volte durante il pathfinding

**Soluzione:**
- Mantenere `self._obstacle_set` aggiornato incrementalmente
- In `update()`: aggiungere nuova testa, rimuovere vecchia coda

**Modifiche:**
```python
class Game:
    def __init__(self, ...):
        self._obstacle_set: Set[Tuple[int, int]] = set()
        
    def update(self):
        # Add new head to obstacle set
        self._obstacle_set.add(new_head)
        
        if not growing:
            # Remove old tail from obstacle set
            self._obstacle_set.discard(old_tail)
```

---

## 2. Ottimizzazione Algoritmi

### 2.1 `food.py` - Spawn Ibrido

**Problema Attuale:**
- `spawn()` itera su tutta la griglia O(W*H) ogni volta

**Soluzione:**
- Fase 1 (Fast): 20 tentativi random - O(1) medio
- Fase 2 (Safe): Scansione esaustiva solo come fallback

**Modifiche:**
```python
def spawn(self, occupied_tiles, grid_width, grid_height):
    # Phase 1: Fast random attempts
    for _ in range(20):
        x = random.randint(0, grid_width - 1)
        y = random.randint(0, grid_height - 1)
        if (x, y) not in occupied_tiles:
            self._position = (x, y)
            return True
    
    # Phase 2: Exhaustive search (only when grid is mostly full)
    # ... existing logic
```

### 2.2 `bot.py` - Pathfinding Efficiente

**Problema Attuale:**
- `_is_path_safe()` esegue BFS completa per ogni cella del percorso A*
- Complessità annidata: O(PathLength * BFS_Search)

**Soluzione:**
- Verificare raggiungibilità coda solo sulla posizione finale del percorso
- Limitare `max_count` della BFS in base alla lunghezza del serpente

**Modifiche:**
```python
def _is_path_safe(self, game, path, grid_width, grid_height):
    if len(path) <= 1:
        return True
    
    # Check only the final position
    final_pos = path[-1]
    # Simulate snake position at final point
    # Check if tail is reachable from final_pos
```

---

## 3. Parallelizzazione Multi-Core (8 Processi)

### 3.1 `main.py` - Integrazione Multiprocessing

**Architettura:**
- Utilizzare `multiprocessing.Pool(processes=8)`
- Ogni worker esegue una singola partita headless
- Risultati raccolti tramite `pool.imap_unordered()`

**Implementazione:**
```python
import multiprocessing

def run_batch_games_parallel(config, strategy, num_runs, audit_logger):
    num_workers = 8  # Physical cores
    
    with multiprocessing.Pool(processes=num_workers) as pool:
        # Create arguments for each run
        args = [(config, strategy, run_id) for run_id in range(num_runs)]
        
        # Execute in parallel with progress tracking
        results = []
        for result in pool.imap_unordered(worker_run_game, args):
            results.append(result)
            # Update progress bar
            update_progress(len(results), num_runs)
    
    return results
```

### 3.2 Worker Function

```python
def worker_run_game(args):
    config, strategy, run_id = args
    # Initialize game without pygame
    game = Game(config, headless=True)
    bot = Bot(strategy)
    
    # Run game to completion
    while game.is_running:
        direction = bot.get_next_move(game)
        game.change_snake_direction(direction)
        game.update()
    
    return compile_result(game, bot, run_id)
```

### 3.3 Progress Bar Asincrona

- La barra viene aggiornata nel processo principale
- Aggiornamento avviene quando un worker completa una run
- Output: `[##########----------] 50% (50/100) - Latest Score: 45`

---

## 4. Efficienza I/O e Audit

### 4.1 `audit_logger.py` - Buffered Writing

**Problema Attuale:**
- File aperto/chiuso per ogni partita
- Overhead significativo in batch massivi

**Soluzione:**
- Accumulare risultati in memoria durante il batch
- Scrivere tutto in un'unica operazione al termine

```python
class AuditLogger:
    def __init__(self, ...):
        self._buffer: List[dict] = []
        self._buffer_size = 100
    
    def log_result(self, ...):
        self._buffer.append(result)
        if len(self._buffer) >= self._buffer_size:
            self._flush_buffer()
    
    def flush(self):
        """Force write all buffered results."""
        if self._buffer:
            with open(self._log_path, 'a') as f:
                for result in self._buffer:
                    f.write(json.dumps(result) + '\n')
            self._buffer.clear()
```

---

## 5. Disaccoppiamento Pygame

### 5.1 Import Condizionale

**Modifica:**
- In modalità headless, evitare completamente l'import di pygame
- Spostare la logica di rendering in un modulo separato

```python
# game.py
def __init__(self, config, headless=False):
    self._headless = headless
    if not headless:
        import pygame
        self._pygame = pygame
```

---

## Fasi di Implementazione

| Fase | Descrizione | File | Priorità |
|------|-------------|------|----------|
| 1 | Strutture Dati O(1) | snake.py, game.py | Alta |
| 2 | Algoritmi Ottimizzati | food.py, bot.py | Alta |
| 3 | Parallelizzazione | main.py | Alta |
| 4 | I/O Buffering | audit_logger.py | Media |
| 5 | Testing & Benchmark | Tutti | Media |

---

## Benchmark Attesi

### Prima dell'Ottimizzazione (stimato)
- 100 runs, griglia 40x30: ~120 secondi
- Tempo medio per run: ~1.2 secondi

### Dopo l'Ottimizzazione (target)
- 100 runs, griglia 40x30: <20 secondi
- Tempo medio per run: <0.2 secondi (con parallelismo)
- **Speedup atteso: >5x**

---

## Verifica del Successo

1. Eseguire benchmark pre-ottimizzazione
2. Implementare Fase 1-3
3. Eseguire benchmark post-ottimizzazione
4. Confrontare tempi e verificare che lo speedup sia >= 5x
5. Verificare che i risultati del bot siano identici (correttezza preservata)
