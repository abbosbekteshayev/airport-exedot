# setup.py
import os
import glob
import fnmatch
import shutil
import sys
from setuptools import setup, Command
from setuptools.command.build_ext import build_ext
from Cython.Build import cythonize
from distutils.errors import DistutilsExecError

# ======================= KONFIGURATSIYA =======================
APP_MODULES_ROOT = "src/apps"  # Bu loyihangizdagi ilovalar joylashgan asosiy papka.

compile_patterns = [
    f"{APP_MODULES_ROOT}/**/views/*.py",
    f"{APP_MODULES_ROOT}/**/services/*.py", 
    f"{APP_MODULES_ROOT}/**/managers/*.py",
    f"{APP_MODULES_ROOT}/**/serializers/*.py",
    f"{APP_MODULES_ROOT}/**/consumers/*.py",
    f"{APP_MODULES_ROOT}/**/models/*.py",
    "src/core/integrations/**/*.py",
    f"{APP_MODULES_ROOT}/*/*.py",
    f"{APP_MODULES_ROOT}/admin.py",


]

exclude_patterns = [
    "**/migrations/*.py",
    "**/tests/*.py",
    "**/urls/*.py",
    "**/settings/*.py",
    "**/__init__.py",
    "src/manage.py",
    "src/config/wsgi.py",
    "src/config/asgi.py",
    "src/config/celery.py",
    "setup.py",  # O'zini o'chirmaslik
]


# =============================================================

def get_files_to_compile():
    """Kompilyatsiya qilinishi kerak bo'lgan barcha .py fayllarni yig'adi."""
    all_files = []

    for pattern in compile_patterns:
        files = glob.glob(pattern, recursive=True)
        all_files.extend(files)

    final_files = []
    for file_path in all_files:
        is_excluded = False
        for exclude_pattern in exclude_patterns:
            if fnmatch.fnmatch(file_path, exclude_pattern) or exclude_pattern in file_path:
                is_excluded = True
                break

        if not is_excluded:
            final_files.append(file_path)

    return list(set(final_files))


class build_ext_clean(build_ext):
    """Kompilyatsiya qilib, .py manba kodlarini o'chiruvchi custom buyruq."""

    def run(self):
        # 1. Asosiy kompilyatsiyani bajarish (.so fayllarini .py yonida yaratadi)
        print("\n--- 🔨 Cython Kompilyatsiyasini Bajarish ---")
        try:
            build_ext.run(self)
        except DistutilsExecError as e:
            print(f"\n❌ Kompilyatsiya xatosi yuz berdi: {e}")
            raise

        # 2. Kompilyatsiya qilingan .py fayllarni o'chirish
        print("\n--- 🗑️ Kompilyatsiyadan so'ng .PY Manba Kodlarini O'chirish ---")

        files_to_delete = get_files_to_compile()
        deleted_count = 0

        for py_file in files_to_delete:
            try:
                os.remove(py_file)
                print(f"✓ O'chirildi: {py_file}")
                deleted_count += 1
            except FileNotFoundError:
                pass
            except Exception as e:
                print(f"⚠️ O'chirishda xatolik {py_file}: {e}")

        print(f"\n✅ Jami o'chirilgan .py manba fayllar: {deleted_count}")
        print("-" * 60)


if __name__ == '__main__':
    source_files = get_files_to_compile()

    # setup.py ni ishga tushirishdan avval Cython va setuptools o'rnatilganligiga ishonch hosil qiling!

    setup(
        name='django_cython_build',
        # build_ext ni custom buyruq bilan almashtirish
        cmdclass={'build_ext': build_ext_clean},
        ext_modules=cythonize(
            source_files,
            build_dir=None,  # --inplace bilan birga ishlash uchun
            compiler_directives={'language_level': "3"}
        )
    )