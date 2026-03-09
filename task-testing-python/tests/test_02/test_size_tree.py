from src.tree_utils_02.size_tree import SizeTree, FileSizeNode
from unittest.mock import patch, MagicMock
import pytest


def test_size_tree_file():
    tree = SizeTree()
    with patch('os.path.getsize', return_value=123):
        node = tree.construct_filenode('file.txt', is_dir=False)
        assert node.size == 123

def test_size_tree_dir():
    tree = SizeTree()
    node = tree.construct_filenode('folder', is_dir=True)
    assert node.size == 4096

def test_size_tree_update():
    tree = SizeTree()
    child = FileSizeNode('f.txt', False, [], 100)
    parent = FileSizeNode('dir', True, [child], 4096)
    
    result = tree.update_filenode(parent)
    assert result.size == 4196  # 4096 + 100