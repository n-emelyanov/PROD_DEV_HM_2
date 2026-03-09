from src.tree_utils_02.tree import Tree, FileNode
from unittest.mock import patch, MagicMock
import pytest


def test_tree_get_all_cases():
    """Все случаи get() в одном тесте"""
    tree = Tree()
    
    # Путь не существует
    with patch('os.path.exists', return_value=False):
        with pytest.raises(AttributeError):
            tree.get('/fake', False)
    
    # Файл с dirs_only=False
    with patch('os.path.exists', return_value=True), patch('os.path.isdir', return_value=False):
        with patch.object(tree, 'construct_filenode', return_value=FileNode("f.txt", False, [])):
            assert tree.get('/f.txt', False) is not None
    
    # Файл с dirs_only=True + recurse=True
    with patch('os.path.exists', return_value=True), patch('os.path.isdir', return_value=False):
        assert tree.get('/f.txt', True, True) is None
    
    # Файл с dirs_only=True + recurse=False -> исключение
    with patch('os.path.exists', return_value=True), patch('os.path.isdir', return_value=False):
        with pytest.raises(AttributeError):
            tree.get('/f.txt', True, False)
    
    # Пустая директория
    with patch('os.path.exists', return_value=True), patch('os.path.isdir', return_value=True), \
         patch('os.listdir', return_value=[]), patch.object(tree, 'construct_filenode', 
               return_value=FileNode("dir", True, [])):
        result = tree.get('/dir', False)
        assert result.name == 'dir' and len(result.children) == 0


def test_tree_filter_empty_nodes():
    """Все случаи filter_empty_nodes() в одном тесте"""
    tree = Tree()
    
    # Удаление пустой директории
    with patch('shutil.rmtree') as mock:
        tree.filter_empty_nodes(FileNode('empty', True, []), '/path/empty')
        mock.assert_called_once_with('/path/empty')
    
    # current_path == '.' -> исключение
    with pytest.raises(ValueError):
        tree.filter_empty_nodes(FileNode('empty', True, []), '.')
    
    # Рекурсивный обход детей
    empty = FileNode('empty', True, [])
    nonempty = FileNode('sub', True, [FileNode('f.txt', False, [])])
    parent = FileNode('parent', True, [empty, nonempty])
    
    with patch('shutil.rmtree') as mock:
        tree.filter_empty_nodes(parent, '/parent')
        mock.assert_called_once_with('/parent/empty')

def test_get_directory_with_files_and_update():
    """Проверяем что дети добавляются и вызывается update_filenode"""
    tree = Tree()
    
    with patch('os.path.exists', return_value=True), \
         patch('os.path.isdir', return_value=True), \
         patch('os.listdir', return_value=['a.txt']), \
         patch('os.path.join', return_value='/dir/a.txt'):
        
        # Создаем дочерний узел
        child = FileNode('a.txt', False, [])
        
        # Мокаем рекурсивный вызов get - исправлено: правильные имена параметров
        original_get = tree.get
        tree.get = lambda path, dirs_only, recurse_call=False: \
            child if 'a.txt' in path else original_get(path, dirs_only, recurse_call)
        
        # Мокаем update_filenode для проверки вызова
        with patch.object(tree, 'update_filenode', wraps=lambda x: x) as mock_update:
            result = tree.get('/dir', False)
            
            # Проверяем что дочерний узел добавился
            assert child in result.children
            # Проверяем что update_filenode вызвался
            mock_update.assert_called_once()


def test_filter_empty_nodes_with_child_recursion():
    """Проверяем рекурсивный вызов filter_empty_nodes для детей"""
    tree = Tree()
    
    child = FileNode('child', True, [])
    parent = FileNode('parent', True, [child])
    
    with patch('os.path.join', return_value='/parent/child'), \
         patch('shutil.rmtree') as mock_rmtree:
        
        # Мокаем сам метод для отслеживания рекурсивных вызовов
        with patch.object(tree, 'filter_empty_nodes', wraps=tree.filter_empty_nodes) as mock_filter:
            tree.filter_empty_nodes(parent, '/parent')
            
            # Проверяем что filter_empty_nodes вызвался для ребенка
            mock_filter.assert_any_call(child, '/parent/child')
            # Проверяем что rmtree вызвался для пустого ребенка
            mock_rmtree.assert_called_once_with('/parent/child')