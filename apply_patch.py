import argparse
import os
import re
import subprocess
import sys
from pathlib import Path

PATCH_FILE_DEFAULT = "patch.txt"

FILE_HEADER_RE = re.compile(r"^=== FILE:\s*(.+?)\s*===\s*$")
BLOCK_RE = re.compile(
    r"<<<<<<< SEARCH\r?\n(.*?)\r?\n=======\r?\n(.*?)\r?\n>>>>>>> REPLACE",
    re.DOTALL,
)


def parse_patch(patch_text: str) -> list[tuple[str, list[tuple[str, str]]]]:
    """پارس کردن فایل patch.txt به لیستی از (مسیر فایل، لیست بلاک‌های search/replace)."""
    lines = patch_text.splitlines(keepends=True)
    sections: list[tuple[str, str]] = []
    current_file: str | None = None
    current_buf: list[str] = []

    for line in lines:
        m = FILE_HEADER_RE.match(line.strip())
        if m:
            if current_file is not None:
                sections.append((current_file, "".join(current_buf)))
            current_file = m.group(1).strip()
            current_buf = []
        else:
            if current_file is not None:
                current_buf.append(line)

    if current_file is not None:
        sections.append((current_file, "".join(current_buf)))

    parsed: list[tuple[str, list[tuple[str, str]]]] = []
    for file_path, body in sections:
        blocks = BLOCK_RE.findall(body)
        if not blocks:
            raise ValueError(f"❌ هیچ بلاک SEARCH/REPLACE معتبری برای فایل '{file_path}' پیدا نشد.")
        parsed.append((file_path, blocks))

    if not parsed:
        raise ValueError("❌ هیچ بخش '=== FILE: ... ===' در فایل پچ پیدا نشد.")
    return parsed


def normalize_lf(text: str) -> str:
    return text.replace("\r\n", "\n")


def detect_eol(text: str) -> str:
    return "\r\n" if "\r\n" in text else "\n"


def validate_and_prepare(
    root: Path, parsed: list[tuple[str, list[tuple[str, str]]]]
) -> tuple[dict[Path, str], dict[Path, str]]:
    """اعتبارسنجی کامل قبل از اعمال؛ برمی‌گرداند: (محتوای اصلی، محتوای جدید)."""
    originals: dict[Path, str] = {}
    updated: dict[Path, str] = {}
    errors: list[str] = []

    for rel_path, blocks in parsed:
        full_path = (root / rel_path).resolve()
        if not full_path.exists():
            errors.append(f"❌ فایل وجود ندارد: {rel_path}")
            continue

        raw_content = full_path.read_text(encoding="utf-8")
        eol = detect_eol(raw_content)
        content_lf = normalize_lf(raw_content)
        originals[full_path] = raw_content

        for idx, (search_raw, replace_raw) in enumerate(blocks, start=1):
            search_lf = normalize_lf(search_raw)
            replace_lf = normalize_lf(replace_raw)
            matches = content_lf.count(search_lf)

            if matches == 0:
                errors.append(
                    f"❌ بلاک #{idx} در '{rel_path}' پیدا نشد (0 match)."
                )
            elif matches > 1:
                errors.append(
                    f"❌ بلاک #{idx} در '{rel_path}' مبهم است ({matches} بار تکرار شده)."
                )
            else:
                content_lf = content_lf.replace(search_lf, replace_lf, 1)

        updated[full_path] = content_lf.replace("\n", eol)

    if errors:
        print("\n".join(errors))
        sys.exit(1)

    return originals, updated


def run_command(cmd: list[str], cwd: Path) -> bool:
    print(f"\n🔍 در حال اجرای تست: {' '.join(cmd)}")
    use_shell = os.name == "nt"
    result = subprocess.run(cmd, cwd=cwd, shell=use_shell)
    return result.returncode == 0


def rollback(originals: dict[Path, str]) -> None:
    print("\n↩️  در حال بازگردانی (Rollback) تمام فایل‌ها به حالت اولیه...")
    for path, content in originals.items():
        path.write_text(content, encoding="utf-8")
    print("✅ Rollback با موفقیت انجام شد.")


def main() -> None:
    parser = argparse.ArgumentParser(description="Smart Atomic Search & Replace Patcher")
    parser.add_argument("patch_file", nargs="?", default=PATCH_FILE_DEFAULT, help="مسیر فایل پچ (پیش‌فرض: patch.txt)")
    parser.add_argument("--dry-run", action="store_true", help="فقط تست اعتبارسنجی بدون تغییر فایل‌ها")
    parser.add_argument("--no-check", action="store_true", help="عدم اجرای tsc بعد از اعمال تغییرات")
    parser.add_argument("--build", action="store_true", help="اجرای npm run build بعد از tsc")
    args = parser.parse_args()

    root = Path.cwd()
    patch_path = (root / args.patch_file).resolve()

    if not patch_path.exists():
        print(f"❌ فایل پچ پیدا نشد: {patch_path}")
        sys.exit(1)

    print(f"📄 در حال خواندن پچ از: {patch_path.name}")
    parsed = parse_patch(patch_path.read_text(encoding="utf-8"))

    print("🧪 مرحله ۱: اعتبارسنجی تمام فایل‌ها و بلاک‌ها (Pre-flight Check)...")
    originals, updated = validate_and_prepare(root, parsed)
    print(f"✅ اعتبارسنجی موفق بود! ({len(updated)} فایل آماده ویرایش)")

    if args.dry_run:
        print("ℹ️  حالت --dry-run فعال است؛ هیچ فایلی تغییر نکرد.")
        return

    print("✍️  مرحله ۲: اعمال تغییرات روی فایل‌ها...")
    try:
        for path, new_content in updated.items():
            path.write_text(new_content, encoding="utf-8")
            print(f"   ✔ {path.relative_to(root)}")
    except Exception as exc:
        print(f"❌ خطا هنگام نوشتن فایل‌ها: {exc}")
        rollback(originals)
        sys.exit(1)

    if not args.no_check:
        if not run_command(["npx", "tsc", "--noEmit"], root):
            print("❌ تست TypeScript (tsc --noEmit) با خطا مواجه شد!")
            rollback(originals)
            sys.exit(1)
        print("✅ تست TypeScript با موفقیت پاس شد.")

        if not run_command(["npm", "test"], root):
            print("❌ تست‌های Unit/Integration (npm test) با خطا مواجه شدند!")
            rollback(originals)
            sys.exit(1)
        print("✅ تست‌های Unit/Integration با موفقیت پاس شدند.")

    if args.build:
        if not run_command(["npm", "run", "build"], root):
            print("❌ تست Build (npm run build) با خطا مواجه شد!")
            rollback(originals)
            sys.exit(1)
        print("✅ تست Build با موفقیت پاس شد.")

    print("\n🎉 تمام تغییرات و تست‌ها با موفقیت انجام شدند!")


if __name__ == "__main__":
    main()