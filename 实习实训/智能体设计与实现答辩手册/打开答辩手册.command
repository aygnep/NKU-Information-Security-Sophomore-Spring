#!/bin/zsh

set -e

HANDBOOK_DIR="/Users/peng/大二下/实习实训/智能体设计与实现答辩手册"
HANDBOOK_HOST="127.0.0.1"
HANDBOOK_PORT="4174"
HANDBOOK_URL="http://$HANDBOOK_HOST:$HANDBOOK_PORT"

clear
echo "========================================"
echo "  智能体设计与实现 · 答辩手册"
echo "========================================"
echo ""

if [[ ! -d "$HANDBOOK_DIR" ]]; then
  echo "[错误] 找不到答辩手册目录："
  echo "$HANDBOOK_DIR"
  read "HANDBOOK_PAUSE?按回车键关闭窗口..."
  exit 1
fi

if [[ ! -f "$HANDBOOK_DIR/dist/client/index.html" ]]; then
  if [[ ! -x "$HANDBOOK_DIR/node_modules/.bin/vinext" ]]; then
    echo "[错误] 尚未生成静态 HTML，且前端依赖不完整。"
    echo "请在本目录执行 npm install 后再试。"
    read "HANDBOOK_PAUSE?按回车键关闭窗口..."
    exit 1
  fi
  echo "正在首次构建答辩手册……"
  cd "$HANDBOOK_DIR"
  npm run build
fi

if lsof -nP -iTCP:"$HANDBOOK_PORT" -sTCP:LISTEN >/dev/null 2>&1; then
  echo "[提示] 答辩手册已经在运行。"
  open "$HANDBOOK_URL"
  exit 0
fi

cd "$HANDBOOK_DIR"
echo "访问地址：$HANDBOOK_URL"
echo "浏览器将自动打开。停止服务请按 Control + C。"
echo ""

(
  for HANDBOOK_ATTEMPT in {1..60}; do
    if curl -fsS "$HANDBOOK_URL/" >/dev/null 2>&1; then
      open "$HANDBOOK_URL"
      exit 0
    fi
    sleep 0.25
  done
) &

exec python3 "$HANDBOOK_DIR/serve_handbook.py" \
  --host "$HANDBOOK_HOST" \
  --port "$HANDBOOK_PORT" \
  --directory "$HANDBOOK_DIR/dist/client"
