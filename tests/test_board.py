"""
test_board.py - Unit tests for Board class
"""

import pytest
from src.board import Board


class TestBoard:
    """Test cases for Board class."""
    
    def test_board_initialization(self):
        """Test board creates with correct dimensions."""
        board = Board(20, 20)
        assert board.width == 20
        assert board.height == 20
    
    def test_is_wall_collision_inside(self):
        """Test positions inside grid don't collide with walls."""
        board = Board(20, 20)
        assert board.is_wall_collision(10, 10) == False
        assert board.is_wall_collision(0, 0) == False
        assert board.is_wall_collision(19, 19) == False
    
    def test_is_wall_collision_outside(self):
        """Test positions outside grid collide with walls."""
        board = Board(20, 20)
        assert board.is_wall_collision(-1, 10) == True
        assert board.is_wall_collision(10, -1) == True
        assert board.is_wall_collision(20, 10) == True
        assert board.is_wall_collision(10, 20) == True
    
    def test_place_food_on_free_cell(self):
        """Test food is placed on unoccupied cell."""
        board = Board(20, 20)
        occupied = {(5, 5), (6, 6), (7, 7)}
        food = board.place_food(occupied)
        
        assert food not in occupied
        assert 0 <= food[0] < 20
        assert 0 <= food[1] < 20
    
    def test_place_food_no_free_cells(self):
        """Test error raised when board is full."""
        board = Board(3, 3)
        occupied = set(board.get_all_cells())
        
        with pytest.raises(ValueError, match="No free cells"):
            board.place_food(occupied)
    
    def test_is_cell_free(self):
        """Test cell freedom checks."""
        board = Board(20, 20)
        occupied = {(5, 5), (6, 6)}
        
        assert board.is_cell_free(10, 10, occupied) == True
        assert board.is_cell_free(5, 5, occupied) == False
        assert board.is_cell_free(-1, 10, occupied) == False
        assert board.is_cell_free(25, 10, occupied) == False
    
    def test_get_all_cells(self):
        """Test getting all grid cells."""
        board = Board(3, 3)
        cells = board.get_all_cells()
        
        assert len(cells) == 9
        assert (0, 0) in cells
        assert (2, 2) in cells
        assert (1, 1) in cells
