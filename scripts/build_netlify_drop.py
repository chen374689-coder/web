# -*- coding: utf-8 -*-
"""生成可直接拖入 https://app.netlify.com/drop 的最新前端部署包。

用法：
    python scripts/build_netlify_drop.py https://你的Render后端域名.onrender.com
"""

from __future__ import annotations

import os
import shutil
import subprocess
import sys
import zipfile
from pathlib import Path

PROJECT = Path(__file__).resolve().parent.parent
DIST_DIR = PROJECT / "dist"
IMAGES_SRC = PROJECT / "src" / "assets" / "images"
OUT_ZIP = PROJECT.parent / "山野咖啡-Netlify部署包-最新版.zip"


def main() -> None:
    if len(sys.argv) < 2 or not sys.argv[1].strip():
        print("用法：python scripts/build_netlify_drop.py <后端公网URL，例如 https://san-wild-coffee-api.onrender.com>")
        sys.exit(1)

    api_base = sys.argv[1].strip().rstrip("/")
    if not (api_base.startswith("https://") or api_base.startswith("http://")):
        print("错误：后端 URL 必须以 https:// 或 http:// 开头")
        sys.exit(1)

    print(f"[1/4] 使用 VITE_API_BASE={api_base} 构建生产前端 dist/ ...")
    env = os.environ.copy()
    env["VITE_API_BASE"] = api_base
    subprocess.run(
        ["npm", "run", "build"],
        cwd=str(PROJECT),
        env=env,
        shell=(os.name == "nt"),
        check=True,
    )

    print("[2/4] 复制商品与门店图片至 dist/images/（Netlify CDN 直出加速）...")
    dist_images = DIST_DIR / "images"
    if dist_images.exists():
        shutil.rmtree(dist_images)
    shutil.copytree(IMAGES_SRC, dist_images)

    print("[3/4] 写入 dist/_redirects（SPA 路由回退 + /api 备用代理）...")
    redirects_content = (
        f"/api/*     {api_base}/api/:splat    200!\n"
        f"/images/*  /images/:splat           200\n"
        f"/*         /index.html              200\n"
    )
    (DIST_DIR / "_redirects").write_text(redirects_content, encoding="utf-8")

    print(f"[4/4] 压缩 dist/ 为 {OUT_ZIP} ...")
    if OUT_ZIP.exists():
        OUT_ZIP.unlink()

    file_count = 0
    with zipfile.ZipFile(OUT_ZIP, "w", compression=zipfile.ZIP_DEFLATED, compresslevel=9) as zf:
        for fp in sorted(DIST_DIR.rglob("*")):
            if fp.is_file():
                rel = fp.relative_to(DIST_DIR)
                zf.write(fp, rel.as_posix())
                file_count += 1

    size_mb = OUT_ZIP.stat().st_size / (1024 * 1024)
    print(f"完成！已生成：{OUT_ZIP}（{file_count} 个文件，{size_mb:.2f} MB）")
    print("直接将此压缩包拖入 https://app.netlify.com/drop 即可上线！")


if __name__ == "__main__":
    main()
