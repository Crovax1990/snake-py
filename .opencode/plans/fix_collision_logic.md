# Piano di Correzione: Logica di Collisione del Serpente

**Data:** 2026-02-20  
**Stato:** Completato  
**Priorità:** Alta

---

## 1. Analisi del Problema

### Bug Identificato
Dopo le ottimizzazioni con `deque` e `body_set`, la logica di collisione presentava un problema critico:

**In `game.py` - `update()`:**
```python
# Move the snake
new_head = self._snake.move()  # new_head viene aggiunta al body_set

# Check for self-collision
if self._snake.is_position_in_body(new_head, exclude_head=True):  # BUG QUI
```

**In `snake.py` - `is_position_in_body()`:**
```python
if exclude_head and pos == self.head:  # new_head È la testa corrente!
    return False
return pos in self._body_set
```

### Il Problema
1. Dopo `move()`, `new_head` è diventata la testa del serpente
2. In `is_position_in_body(new_head, exclude_head=True)`:
   - `pos == self.head` è `True` perché `new_head` è ora la testa
   - La funzione restituisce `False` immediatamente
3. **Risultato**: Le collisioni con il corpo vengono ignorate!

---

## 2. Soluzione Implementata

### Modifiche a `snake.py`

#### Nuovo Metodo: `would_collide()`
```python
def would_collide(self, next_pos: Tuple[int, int]) -> bool:
    """
    Check if moving to next_pos would cause a self-collision.
    """
    tail_will_move = not self._grow_pending
    
    if tail_will_move and next_pos == self.tail:
        return False
    
    if tail_will_move:
        return next_pos in self._body_set and next_pos != self.tail
    else:
        return next_pos in self._body_set
```

#### Nuovo Metodo: `get_next_head_position()`
```python
def get_next_head_position(self) -> Tuple[int, int]:
    dx, dy = self._direction.value
    return (self.head[0] + dx, self.head[1] + dy)
```

### Modifiche a `game.py`

#### Aggiornamento di `update()`
Il controllo collisioni avviene **PRIMA** del movimento:
```python
# Calculate next head position BEFORE moving
next_head = self._snake.get_next_head_position()

# Check for wall collision BEFORE moving
if not (0 <= next_head[0] < grid_width and 0 <= next_head[1] < grid_height):
    # Wall collision

# Check for self-collision BEFORE moving
if self._snake.would_collide(next_head):
    # Self collision

# Now move the snake (collision checks passed)
new_head = self._snake.move()
```

---

## 3. Test Implementati

### File: `tests/test_collision.py`

**19 Test Cases:**
- `TestSnakeCollision` (8 tests): Integrità body_set, is_position_in_body
- `TestGameCollision` (5 tests): Collisioni muro, self-collision
- `TestSnakeMovement` (4 tests): Movimento e direzione
- `TestBodySetConsistency` (2 tests): Consistenza dopo move multiple

**Risultati:**
```
Ran 19 tests in 0.002s
OK
```

---

## 4. Impatto sulle Performance

### Prima del Fix (collisioni non rilevate correttamente)
- Avg Score: 78.9 (artificialmente alto)
- Collisioni ignorate portavano a score più alti

### Dopo il Fix (collisioni rilevate correttamente)
- Avg Score: 46.9 (valore reale)
- Le collisioni ora terminano il gioco correttamente

**Nota:** Il calo dello score è **atteso e corretto**. Il comportamento precedente era buggato.

---

## 5. File Modificati

1. `snake.py` - Aggiunti `would_collide()` e `get_next_head_position()`
2. `game.py` - Aggiornato `update()` per controllo pre-movimento
3. `tests/test_collision.py` - Nuovo file di test (19 test cases)

---

## 6. Lezioni Apprese

1. Quando si usa `exclude_head=True`, bisogna considerare che dopo `move()` la nuova posizione è diventata la testa
2. I controlli di collisione devono avvenire **prima** di modificare lo stato, non dopo
3. Test esaustivi sono essenziali quando si ottimizzano strutture dati critiche
