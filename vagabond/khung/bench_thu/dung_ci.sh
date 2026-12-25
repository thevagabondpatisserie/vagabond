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
git clone --branch version-16 --single-branch https://github.com/frappe/frappe.git "$nguon/frappe"
git -C "$nguon/frappe" checkout -b vgb-pinned 97a5dd93ca5883bcc9c4ef9834120c5cba397b67
git clone --branch version-16 --single-branch https://github.com/frappe/erpnext.git "$nguon/erpnext"
git -C "$nguon/erpnext" checkout -b vgb-pinned af63cde4941570ec7b9e12422c68302762cfcf91
bench init "$VGB_BENCH" --python "$(command -v python)" --frappe-path "$nguon/frappe" --frappe-branch vgb-pinned --skip-assets --skip-redis-config-generation --no-backups
cd "$VGB_BENCH"
bench set-config -g redis_cache redis://127.0.0.1:6379/0
bench set-config -g redis_queue redis://127.0.0.1:6379/1
bench set-config -g redis_socketio redis://127.0.0.1:6379/2
# Banking build đọc ../../../sites theo vị trí vật lý. Clone vào apps,
# không soft-link ra ngoài bench khiến Vite tìm nhầm common_site_config.
bench get-app --skip-assets --branch vgb-pinned "$nguon/erpnext"
bench get-app --skip-assets --soft-link "$GITHUB_WORKSPACE"
bench new-site bench-ci.localhost --db-host 127.0.0.1 --db-port 3306 --mariadb-user-host-login-scope '%' --db-root-password bench-only-password --admin-password bench-only-admin
bench --site bench-ci.localhost set-config vagabond_bench_thu 1
bench --site bench-ci.localhost set-config mute_emails 1
bench --site bench-ci.localhost set-config disable_scheduler 1
# Frappe 16 chỉ đọc cờ này từ common_site_config, không từ site_config.
bench set-config -g server_script_enabled 1
bench --site bench-ci.localhost install-app erpnext
bench --site bench-ci.localhost install-app vagabond
bench --site bench-ci.localhost execute vagabond.khung.bench_thu.nen_bench.dung
bench --site bench-ci.localhost execute vagabond.khung.bench_thu.nang_cap_ci.chuan_bi
# Dien tap nang nen: site dung bang nen cu, doi sang nen moi roi moi migrate,
# giong duong Frappe Cloud se di.
git -C apps/frappe fetch -q "$nguon/frappe" version-16
git -C apps/frappe checkout -f -B vgb-pinned 1e59ebb8121933131de8bea83d58e8e6c80ac43b
git -C apps/erpnext fetch -q "$nguon/erpnext" version-16
git -C apps/erpnext checkout -f -B vgb-pinned 3eb2a9435466b6b12667f37d0ef8318ba4f0ca35
bench setup requirements
for luot in 1 2; do
  bench --site bench-ci.localhost migrate 2>&1 | tee "$VGB_ARTIFACTS/migrate-$luot.log"
done
bench --site bench-ci.localhost execute vagabond.khung.bench_thu.nang_cap_ci.doi_chieu 2>&1 | tee "$VGB_ARTIFACTS/doi-chieu-migrate.log"
bench build --apps frappe,erpnext,vagabond --force 2>&1 | tee "$VGB_ARTIFACTS/build-assets.log"
python - <<'PY'
import json, os, subprocess
from pathlib import Path
ket = {ten: subprocess.check_output(['git', '-C', noi, 'rev-parse', 'HEAD'], text=True).strip()
       for ten, noi in [('vagabond', os.environ['GITHUB_WORKSPACE']), ('frappe', 'apps/frappe'), ('erpnext', 'apps/erpnext')]}
Path(os.environ['VGB_ARTIFACTS'], 'sha.json').write_text(json.dumps(ket, indent=2))
print(json.dumps(ket))
PY
