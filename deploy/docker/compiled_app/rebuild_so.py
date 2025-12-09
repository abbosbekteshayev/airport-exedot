#!/usr/bin/env python3
"""
Скрипт для пересборки .so файлов из .c файлов для текущей версии Python.
Используется в Dockerfile для пересборки модулей под Python 3.12.
"""
import os
import sys
import glob

# Используем setuptools вместо distutils (distutils удален в Python 3.12)
try:
    from setuptools import setup, Extension
    from setuptools.command.build_ext import build_ext
    import sysconfig
    USE_SETUPTOOLS = True
except ImportError:
    # Fallback для старых версий Python
    from distutils.core import setup, Extension
    from distutils.command.build_ext import build_ext
    import distutils.sysconfig as sysconfig
    USE_SETUPTOOLS = False

def rebuild_so_files():
    """Пересобирает все .so файлы из .c файлов для текущей версии Python."""
    # Получаем пути Python
    if USE_SETUPTOOLS:
        python_inc = sysconfig.get_path('include')
    else:
        python_inc = sysconfig.get_python_inc()
    
    # Находим все .c файлы
    base_dir = os.path.dirname(os.path.abspath(__file__))
    src_dir = os.path.join(base_dir, 'src')
    
    c_files = []
    for root, dirs, files in os.walk(src_dir):
        if '__pycache__' in root:
            continue
        for file in files:
            if file.endswith('.c'):
                c_files.append(os.path.join(root, file))
    
    print(f"Found {len(c_files)} .c files to recompile")
    
    # Компилируем каждый .c файл
    for c_file in c_files:
        dir_path = os.path.dirname(c_file)
        base_name = os.path.basename(c_file)[:-2]  # убираем .c
        
        # Создаем extension модуль
        ext = Extension(
            name=base_name,
            sources=[c_file],
            include_dirs=[python_inc],
            extra_compile_args=['-O2', '-fPIC'],
            language='c'
        )
        
        # Собираем на месте
        old_cwd = os.getcwd()
        try:
            os.chdir(dir_path)
            setup(
                name=base_name,
                ext_modules=[ext],
                script_args=['build_ext', '--inplace']
            )
            print(f"✓ Compiled: {c_file}")
        except Exception as e:
            print(f"✗ Failed: {c_file} - {e}")
            import traceback
            traceback.print_exc()
        finally:
            os.chdir(old_cwd)
    
    print("=== Recompilation complete ===")

if __name__ == '__main__':
    rebuild_so_files()

