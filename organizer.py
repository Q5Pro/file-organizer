"""
File Organizer - Dosyaları uzantıya göre otomatik klasörlere düzenler.
İndirilenler klasörünü toplu temizlemek için idealdir.

Kullanım:
    python organizer.py ~/İndirilenler
    python organizer.py ~/İndirilenler --dry-run    # önizleme
    python organizer.py ~/İndirilenler --target ~/Düzenli
"""

import argparse
import shutil
import sys
from pathlib import Path
from collections import defaultdict

CATEGORIES = {
    "Resimler":   {".jpg", ".jpeg", ".png", ".gif", ".webp", ".svg", ".bmp", ".ico", ".tiff"},
    "Videolar":   {".mp4", ".mkv", ".avi", ".mov", ".wmv", ".flv", ".webm", ".m4v"},
    "Müzik":      {".mp3", ".flac", ".wav", ".aac", ".ogg", ".m4a", ".wma"},
    "Belgeler":   {".pdf", ".doc", ".docx", ".xls", ".xlsx", ".ppt", ".pptx", ".odt", ".txt", ".md"},
    "Arşivler":   {".zip", ".rar", ".7z", ".tar", ".gz", ".bz2", ".xz"},
    "Kod":        {".py", ".js", ".ts", ".go", ".rs", ".c", ".cpp", ".h", ".java", ".rb", ".php", ".sh", ".css", ".html"},
    "Veri":       {".json", ".xml", ".csv", ".yaml", ".yml", ".toml", ".sql", ".db"},
    "Yürütülebilir": {".exe", ".msi", ".dmg", ".pkg", ".deb", ".rpm", ".appimage"},
}


def get_category(ext: str) -> str:
    ext = ext.lower()
    for category, extensions in CATEGORIES.items():
        if ext in extensions:
            return category
    return "Diğer"


def organize(source_dir: Path, target_dir: Path, dry_run: bool):
    files = [p for p in source_dir.iterdir() if p.is_file()]

    if not files:
        print(f"'{source_dir}' içinde dosya bulunamadı.")
        return

    moved = defaultdict(int)
    skipped = 0

    print(f"{'[DRY-RUN] ' if dry_run else ''}Kaynak: {source_dir}")
    print(f"Hedef:   {target_dir}\n")

    for path in sorted(files):
        category = get_category(path.suffix)
        dest_folder = target_dir / category
        dest_path = dest_folder / path.name

        if dest_path.exists():
            print(f"  ⚠ Atlandı (hedef mevcut): {path.name}")
            skipped += 1
            continue

        print(f"  → {path.name}  →  {category}/")

        if not dry_run:
            dest_folder.mkdir(parents=True, exist_ok=True)
            shutil.move(str(path), str(dest_path))

        moved[category] += 1

    print(f"\n{'[DRY-RUN] ' if dry_run else ''}Özet:")
    for cat, count in sorted(moved.items()):
        print(f"  {cat}: {count} dosya")
    if skipped:
        print(f"  Atlandı: {skipped} dosya")
    total = sum(moved.values())
    print(f"  Toplam: {total} dosya {'taşınacak' if dry_run else 'taşındı'}")


def main():
    parser = argparse.ArgumentParser(description="Dosyaları uzantıya göre klasörlere düzenler")
    parser.add_argument("source", help="Düzenlenecek kaynak klasör")
    parser.add_argument("--target", help="Hedef klasör (varsayılan: kaynak klasörün içi)")
    parser.add_argument("--dry-run", action="store_true", help="Önizleme modu, hiçbir dosyayı taşıma")
    args = parser.parse_args()

    source = Path(args.source).expanduser().resolve()
    if not source.is_dir():
        print(f"Hata: '{source}' bir klasör değil.")
        sys.exit(1)

    target = Path(args.target).expanduser().resolve() if args.target else source
    organize(source, target, args.dry_run)


if __name__ == "__main__":
    main()
