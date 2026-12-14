#!/usr/bin/env bash
# #257: lifecycle web CI riêng, dừng server kể cả khi kiểm hỏng.
set -euo pipefail
[[ "${GITHUB_ACTIONS:-}" == "true" ]] || { echo 'Chỉ dùng runner CI riêng.'; exit 1; }
: "${VGB_BENCH:?}"
: "${VGB_ARTIFACTS:?}"
: "${GITHUB_WORKSPACE:?}"
cd "$VGB_BENCH"
cd sites
# Dấu gửi Pancake phải sống qua worker chết; chỉ chạy trên bench dùng một lần.
../env/bin/python -m vagabond.khung.staging.day_pancake_ci 2>&1 | tee "$VGB_ARTIFACTS/pancake-durable.log"
export VGB_STAGING_VAN_DON=1
export VGB_STAGING_NHAN=1
export VGB_STAGING_SAN_XUAT=1
export VGB_STAGING_HANG_TANG=1
export VGB_STAGING_THANH_TOAN=1
../env/bin/python -m vagabond.khung.staging.phuc_vu_ci > "$VGB_ARTIFACTS/web.log" 2>&1 &
web_pid=$!
trap 'kill "$web_pid" 2>/dev/null || true; wait "$web_pid" 2>/dev/null || true' EXIT
for lan in $(seq 1 60); do
  kill -0 "$web_pid" || { cat "$VGB_ARTIFACTS/web.log"; exit 1; }
  if curl --silent --fail http://127.0.0.1:8000/api/method/ping > /dev/null; then break; fi
  sleep 1
done
curl --silent --fail http://127.0.0.1:8000/api/method/ping
hong=0
cd "$GITHUB_WORKSPACE"
python3 -m unittest vagabond.khung.staging.thu_do_truy_van vagabond.khung.staging.thu_doc_nguon vagabond.khung.staging.thu_ten_ho_so || hong=1
node vagabond/khung/staging/thu_tai_van_don.cjs || hong=1
node vagabond/khung/staging/thu_quyen_nen.cjs || hong=1
node vagabond/khung/staging/kiem_man.cjs || hong=1
node vagabond/khung/staging/kiem_pancake.cjs || hong=1
node vagabond/khung/staging/thu_loi_pancake.cjs || hong=1
# #403: thẻ chờ duyệt trả trước ERP đo trên Chromium thật (CSS .card).
node vagabond/khung/staging/do_the_cho_549.cjs || hong=1
# Cac fixture dung ma rieng. Thu bang chung tung cua ke ca cua truoc do,
# nhung van tra ma loi cuoi; khong bo qua failure de lam CI xanh.
for cua in van_don nhan_hang san_xuat hang_tang thanh_toan; do
  cd "$GITHUB_WORKSPACE"
  node "vagabond/khung/staging/kiem_${cua}.cjs" || hong=1
  cd "$VGB_BENCH/sites"
  ../env/bin/python -m "vagabond.khung.staging.${cua}_ci" 2>&1 | tee "$VGB_ARTIFACTS/${cua}-kiem-db.log" || hong=1
done
# Kiểm bánh tự đồng bộ nguồn: chạy sau verifier vận đơn để log đối chiếu
# ba bước của vận đơn vẫn độc lập. Mọi lỗi vẫn làm gate đỏ.
cd "$GITHUB_WORKSPACE"
node vagabond/khung/staging/kiem_kiem_banh.cjs || hong=1
node vagabond/khung/staging/kiem_vai.cjs || hong=1
node vagabond/khung/staging/kiem_man_theo_vai.cjs || hong=1
# v808 (#772): D1 đến từ after_migrate hai lượt; dựng món giả D1 rồi chụp ô Bếp phụ trách.
cd "$VGB_BENCH/sites"
../env/bin/python -m vagabond.khung.staging.bep_d1_ci 2>&1 | tee "$VGB_ARTIFACTS/bep-d1-fixture.log" || hong=1
cd "$GITHUB_WORKSPACE"
node vagabond/khung/staging/chup_bep_d1.cjs || hong=1
# v716: bộ tự kiểm SEO trên site preview (đọc như Googlebot, Bingbot và như khách 390 px), bảng kết
# quả hiện ở Summary. Chỉ trượt khi một trang đang đạt bị tụt so với mốc cong_cu/seo/moc_preview.json.
# Trước đó đặt khoá IndexNow thử và gửi thử (site thử không gửi ra ngoài, chỉ ghi log chạy thử).
cd "$VGB_BENCH/sites"
../env/bin/python -m vagabond.khung.staging.seo_ci 2>&1 | tee "$VGB_ARTIFACTS/seo-ci.log" || hong=1
cd "$GITHUB_WORKSPACE"
node cong_cu/kiem_seo.cjs --goc http://127.0.0.1:8000 --che-do pr --moc cong_cu/seo/moc_preview.json \
  --dich "$VGB_ARTIFACTS/seo" --khoa-indexnow "$(cat "$VGB_ARTIFACTS/indexnow-khoa.txt" 2>/dev/null || true)" || hong=1
node vagabond/khung/staging/chup_indexnow.cjs || hong=1
# Tải benchmark chỉ dựng sau toàn bộ ca chức năng/quyền, không đổi fixture
# trước khi chúng được nghiệm thu. Không đo trên nền đang lỗi.
if [[ "$hong" == 0 ]]; then
  for man in van_don kiem_banh ho_so; do
    cd "$VGB_BENCH/sites"
    if ../env/bin/python -m "vagabond.khung.staging.tai_${man}_ci" 2>&1 | tee "$VGB_ARTIFACTS/tai-${man}.log"; then
      cd "$GITHUB_WORKSPACE"
      node "vagabond/khung/staging/do_${man}.cjs" || hong=1
    else
      hong=1
    fi
  done
fi
if [[ "$hong" == 0 ]]; then
  cd "$GITHUB_WORKSPACE"
  VGB_DOI_CHUNG_VD=1 node vagabond/khung/staging/do_van_don.cjs || hong=1
  python3 -m vagabond.khung.staging.tong_hop_do "$VGB_ARTIFACTS" || hong=1
  cd "$VGB_BENCH/sites"
  ../env/bin/python -m vagabond.khung.staging.doi_chung_ho_so || hong=1
fi
exit "$hong"
