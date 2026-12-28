#!/usr/bin/env bash
# Chi dung trong runner GitHub dung mot lan. Khong nhan site san xuat.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == "true" ]] || { echo "Chi chay tren GitHub Actions"; exit 1; }
: "${VGB_BENCH:?}"
: "${VGB_ARTIFACTS:?}"
mkdir -p "$VGB_ARTIFACTS"
exec > >(tee "$VGB_ARTIFACTS/dung-bench.log") 2>&1
# CI56: kho Chrome của runner có Packages.gz lệch hash, trong khi bench
# dùng Chromium do Playwright tải riêng. Chỉ bỏ dòng kho Chrome khỏi các
# .list trên runner dùng một lần; giữ kiểm chữ ký/hash và các kho còn lại.
# Nếu runner đổi sang định dạng khác thì apt vẫn lỗi, không bỏ qua lỗi đó.
sudo python3 - <<'PY_APT'
from pathlib import Path
import re
for p in Path('/etc/apt/sources.list.d').glob('*.list'):
    cu = p.read_text()
    moi = ''.join('# vgb-ci: ' + s if re.match(
        r'^\s*deb(?:-src)?\s+.*https?://dl\.google\.com/linux/chrome(?:-stable)?/deb(?:/|\s)', s)
        else s for s in cu.splitlines(keepends=True))
    if moi != cu:
        p.write_text(moi)
        print('CI bỏ kho Chrome không dùng:', p.name)
PY_APT
sudo apt-get update -qq
sudo apt-get install -y --no-install-recommends libmariadb-dev pkg-config libldap2-dev libsasl2-dev libpango-1.0-0 libharfbuzz0b libpangoft2-1.0-0 redis-tools
# PR263 cần đo bản in bằng cùng engine WebKit, không chỉ đếm HTML.
curl -fsSL https://github.com/wkhtmltopdf/packaging/releases/download/0.12.6.1-3/wkhtmltox_0.12.6.1-3.jammy_amd64.deb -o /tmp/wkhtml.deb
echo '4f723b2691ad8638a9df960e0421d346d7315083e3583a334f33362280ddba15  /tmp/wkhtml.deb' | sha256sum -c -
sudo apt-get install -y /tmp/wkhtml.deb
python -m pip install 'frappe-bench @ git+https://github.com/frappe/bench.git@c9d12503d9d7fbfd94086c3de3cd4ac23dd44823'
npm install --global yarn@1.22.22
nguon="$RUNNER_TEMP/vgb-core"
mkdir -p "$nguon"
# #1120: chỉ tải đúng một bản đã ghim, không tải cả lịch sử (hai lần clone đầy đủ tốn khoảng 95 giây).
# SHA vẫn do git kiểm nội dung, nên bản tải về không thể khác bản đã ghim.
tai_nguon() {
  git init -q -b vgb-pinned "$nguon/$1"
  git -C "$nguon/$1" remote add origin "https://github.com/frappe/$1.git"
  git -C "$nguon/$1" fetch -q --depth 1 origin "$2"
  git -C "$nguon/$1" reset -q --hard "$2"
}
tai_nguon frappe f33ac3f00ab818e21b25ddbec93efb653fd9aa1b &
tai_frappe=$!
tai_nguon erpnext de591661b9ba0bd3f62ac25b99b5c85c723515f6
wait "$tai_frappe"
bench init "$VGB_BENCH" --python "$(command -v python)" --frappe-path "$nguon/frappe" --frappe-branch vgb-pinned --skip-assets --skip-redis-config-generation --no-backups
cd "$VGB_BENCH"
bench set-config -g redis_cache redis://127.0.0.1:6379/0
bench set-config -g redis_queue redis://127.0.0.1:6379/1
bench set-config -g redis_socketio redis://127.0.0.1:6379/2
# Banking build đọc ../../../sites theo vị trí vật lý. Clone vào apps,
# không soft-link ra ngoài bench khiến Vite tìm nhầm common_site_config.
bench get-app --skip-assets --branch vgb-pinned "$nguon/erpnext"
bench get-app --skip-assets --soft-link "$GITHUB_WORKSPACE"
echo MOC-HET-TAI; exit 0
