/* Máy chủ giả phải cấp đúng quyền Python, cả khi cảnh cũ ghi đè khoi_dong. */
'use strict';
const assert = require('assert/strict'), fs = require('fs'), path = require('path');
const goc = path.resolve(__dirname, '../../../..');
const tinh = require('./du_lieu_o_1113.cjs');
const that = tinh.tinh;
let soLan = 0;
tinh.tinh = (...args) => { soLan++; return that(...args); }; // Đếm, vẫn chạy Python thật.
const DL = require(path.join(goc, 'cong_cu/ui_b/du_lieu_thu.cjs'));
const BOOT = 'vagabond.nhan_su.khoi_dong', RETRY = 'vagabond.nhan_su.o_duoc_vao';
const USER = 'frappe.auth.get_logged_user', DM = 'vagabond.khung.ds.danh_ba';
const goi = JSON.parse(fs.readFileSync(0, 'utf8'));
const fields = ['quyen_nen','cham_cong','ho_so_nv','brief','ke_hoach_mkt','tim_si','atelier_tao','danh_muc'];
const tra = (m, vai) => DL.tra('/api/method/' + m, {}, vai).message;
function kiem(vai, active) {
  const k = tra(BOOT, vai), q = k.o_trang_chu;
  if (active) { assert.equal(q.hieu_luc, active.hieu_luc); assert.deepEqual(q.ma, active.ma); }
  else assert(q && q.ma.length > 30, 'khởi động phải có ô theo quyền, không chỉ ô chung');
  assert.equal(q.loi, k.cham_cong === null);
  assert.equal(q.user, tra(USER, vai));
  assert.deepEqual(q.vai, k.vai);
  assert.deepEqual(q.danh_muc, Object.fromEntries(tra(DM, vai).map(o => [o.ma, o.ten])));
  assert.deepEqual(q.danh_muc, k.danh_muc);
  for (const f of ['cham_cong', 'ho_so_nv']) assert.deepEqual(q[f], k[f]);
  const context = Object.fromEntries(fields.map(f => [f,k[f]]));
  if (!active) assert.deepEqual(q.ma, that(k.vai, context).ma, vai + ': bằng phép Python thật');
  assert.deepEqual(tra(RETRY, vai), q, 'thử lại cùng hợp đồng khởi động');
  return k;
}
for (const [vai, k] of Object.entries({sales:'sales', 'quay-goi':'quay', 'giao-hang':'shipper', marketing:'marketing', 'bep-goi':'bep'})) {
  DL.dat({});
  const n = soLan, boot = kiem(vai);
  assert.deepEqual(boot.vai, goi[k], 'đúng gói GOI ' + k);
  assert.equal(soLan, n + 1, 'khởi động và thử lại chỉ gọi Python một lần');
  boot.o_trang_chu.ma.length = 0; boot.vai.push('Không có thật');
  assert.deepEqual(tra(BOOT, vai).vai, goi[k]);
  assert(tra(BOOT, vai).o_trang_chu.ma.length > 30, 'không làm bẩn bộ nhớ');
  assert.equal(soLan, n + 1, 'lặp cùng vai dùng bộ nhớ');
}
assert.deepEqual(tra(BOOT, 'quay').vai, ['Quầy', 'Sales User', 'Stock User']);
assert.deepEqual(tra(BOOT, 'bep').vai, ['Bếp', 'Manufacturing User', 'Stock User']);
// Cảnh cũ lấy KD rồi sửa cờ sau đó: phải tính lại, không dùng o_trang_chu cũ.
const kd = tra(BOOT, 'sales');
kd.brief = 2; kd.ke_hoach_mkt = 2; kd.tim_si = 1;
kd.ho_so_nv = {ma:'HS-GIA'}; kd.cham_cong = {nv:1, ql:0};
const overrides = {
  [BOOT]: {message:kd}, [USER]: {message:'canh.thu@example.invalid'},
  [DM]: {message:[{ma:'DMSP',ten:'Sản phẩm thử'}]}
};
DL.dat(overrides);
let n = soLan;
const assigned = kiem('sales');
assert(assigned.o_trang_chu.ma.includes('BRIEF'));
assert(assigned.o_trang_chu.ma.includes('KHMKT'));
assert.equal(soLan, n + 1, 'đổi ngữ cảnh không lấy quyền cũ');
kd.brief = 1; kd.ke_hoach_mkt = 1;
const unassigned = kiem('sales');
assert(!unassigned.o_trang_chu.ma.includes('BRIEF'));
assert(!unassigned.o_trang_chu.ma.includes('KHMKT'));
overrides[USER].message = 'canh.khac@example.invalid';
assert.equal(kiem('sales').o_trang_chu.user, 'canh.khac@example.invalid');
DL.dat({});
assert.notEqual(tra(BOOT, 'sales').o_trang_chu.user, 'canh.khac@example.invalid');
DL.dat({[BOOT]:{exc:'lỗi giả'}});
assert.deepEqual(DL.tra('/api/method/' + BOOT, {}, 'sales'), {exc:'lỗi giả'});
// Mọi cảnh cũ khai boot đều đi qua bộ chuẩn hóa, không cần chép quyền vào mỗi tệp.
let soCanh = 0;
const thuMuc = path.join(goc, 'cong_cu/ui_b');
for (const file of fs.readdirSync(thuMuc).filter(f => /^kich_ban.*\.cjs$/.test(f) && f !== 'kich_ban_1113_phan_quyen.cjs')) {
  if (!fs.readFileSync(path.join(thuMuc,file),'utf8').includes(BOOT)) continue;
  DL.dat({});
  const scenes = require(path.join(thuMuc, file));
  for (const scene of scenes) {
    if (!scene.du_lieu || !scene.du_lieu[BOOT]) continue;
    DL.dat(scene.du_lieu);
    const active = scene.du_lieu[BOOT].message && scene.du_lieu[BOOT].message.o_trang_chu;
    const k = kiem(scene.vai || 'quan-tri', active && active.hieu_luc ? active : null);
    assert(k.o_trang_chu, file + ': ' + scene.ten);
    soCanh++;
  }
}
const kichBan = path.join(thuMuc, 'kich_ban_1113_phan_quyen.cjs');
for (const vai of ['sales','quay-goi','giao-hang','marketing','bep-goi']) {
  process.argv = ['node','chup.cjs','--vai',vai];
  delete require.cache[require.resolve(kichBan)];
  const scenes = require(kichBan);
  assert.equal(scenes.length,1, 'chỉ chụp cảnh đúng --vai');
  assert.equal(scenes[0].vai,vai);
  DL.dat(scenes[0].du_lieu);
  const k = kiem(vai);
  if (vai === 'sales') assert(!k.o_trang_chu.ma.includes('BRIEF'));
  if (vai === 'marketing') assert(k.o_trang_chu.ma.includes('BRIEF'));
}
console.log(JSON.stringify({ok:true,canh_cu:soCanh,canh_moi:5}));
