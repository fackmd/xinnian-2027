#!/usr/bin/env bash
# 准备构建/部署所需的静态资源：MQTT 客户端、标题字体、应用图标，并同步网页到安卓资源目录。
# 本地已有这些文件时会直接复用；GitHub Actions 里会从 unpkg 拉取。
set -euo pipefail
cd "$(dirname "$0")/.."
mkdir -p web/fonts web/icons android/app/src/main/assets/www

if [ ! -s web/mqtt.min.js ]; then
  echo "下载 mqtt.min.js ..."
  curl -fsSL --retry 3 --max-time 90 https://unpkg.com/mqtt@5.10.4/dist/mqtt.min.js -o web/mqtt.min.js
fi

if [ ! -s web/fonts/zcool-kuaile.woff2 ]; then
  echo "下载标题字体 ..."
  curl -fsSL --retry 3 --max-time 120 \
    https://unpkg.com/@fontsource/zcool-kuaile@5.0.0/files/zcool-kuaile-chinese-simplified-400-normal.woff2 \
    -o web/fonts/zcool-kuaile.woff2 || echo "字体下载失败，将使用系统字体回退"
fi

if ! python3 -c "import PIL" >/dev/null 2>&1; then
  python3 -m pip install --quiet --break-system-packages pillow \
    || python3 -m pip install --quiet pillow \
    || pip install --quiet pillow
fi
python3 scripts/make_icons.py

rm -rf android/app/src/main/assets/www
mkdir -p android/app/src/main/assets/www
cp -r web/. android/app/src/main/assets/www/
echo "资源准备完成"
