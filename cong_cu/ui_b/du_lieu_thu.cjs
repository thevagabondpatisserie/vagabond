/* Máy chủ GIẢ cho máy chụp: trả dữ liệu thử có kiểm soát cho từng lời gọi /api/.
 * Tên người, món, số tiền là dữ liệu bịa cho việc chụp, không lấy từ site thật.
 * Trả undefined nghĩa là "chưa có dữ liệu thử": máy chụp ghi lại tên để bổ sung. */
'use strict';
var ghiDe = {};
var VAI = {
  'quan-tri': ['System Manager', 'Giám đốc', 'Accounts Manager', 'Accounts User', 'Stock Manager', 'Stock User', 'Sales User', 'Sales Manager',
    'Purchase User', 'Purchase Manager', 'Manufacturing User', 'Manufacturing Manager', 'Quản lý cửa hàng', 'Quầy', 'Bếp', 'Kho', 'Marketing', 'AP Giám đốc'],
  'quay': ['Quầy', 'Sales User', 'Stock User'],
  'bep': ['Bếp', 'Manufacturing User', 'Stock User'],
  // v1113: gói thật; giữ quay/bep ở trên cho các kịch bản cũ.
  'quay-goi': ['Sales User', 'Bộ phận đặt hàng', 'Nhan hang dieu chuyen', 'Kiểm kê viên'],
  'bep-goi': ['Manufacturing User', 'Bếp phó', 'Bộ phận đặt hàng', 'Kiểm kê viên'],
  'giao-hang': ['Shipper'],
  // v900: nhân viên Thu mua (không phải quản lý), dùng cho ảnh trợ lý tạo app.
  'thu-mua': ['Purchase User', 'Stock User'],
  // v1101: đúng bộ vai gói Sales và gói Marketing (nguoi_dung.GOI), chụp hai phân hệ Khách hàng, Marketing.
  'sales': ['Sales User', 'Sales Manager', 'VGB - Quản lý khuyến mãi', 'Vagabond Bao cao', 'Bộ phận đặt hàng', 'Nhan hang dieu chuyen', 'Kiểm kê viên'],
  'marketing': ['Marketing', 'Bộ phận đặt hàng', 'Nhan hang dieu chuyen', 'Kiểm kê viên']
};
const quyenPython = require('../../vagabond/khung/kiem_thu/hanh_vi/du_lieu_o_1113.cjs');
const nhoQuyen = new Map();
const DANH_MUC = [{ ma: 'DMSP', ten: 'Sản phẩm' }, { ma: 'DMNCC', ten: 'Nhà cung cấp' },
  { ma: 'DMKH', ten: 'Khách hàng' }, { ma: 'DMKHO', ten: 'Kho' }];
const BOOT = 'vagabond.nhan_su.khoi_dong';
function ghi(m, than, macDinh) {
  return m in ghiDe ? (typeof ghiDe[m] === 'function' ? ghiDe[m](than) : ghiDe[m]) : macDinh;
}
function khoiDong(vai, than) {
  const raw = ghi(BOOT, than, {message: {}});
  if (!raw || !raw.message) return raw; // Cảnh cố ý giả lỗi vẫn giữ lỗi.
  const k = Object.assign({
    kho: ['Kho Tổng - TV', 'Bếp Pastry - TV', 'Cửa hàng Trần Cao Vân - TV'],
    nhom: [{ name: 'Thành phẩm Bánh', parent_item_group: 'Bán ra', is_group: 0, custom_bep_phu_trach: 'Bếp Pastry' }],
    vai: VAI[vai] || VAI['quan-tri'], toi: { full_name: 'Nguyễn Thử Nghiệm', bo_phan: 'Quản lý' },
    quyen_nen: null, cham_cong: {}, ho_so_nv: null, brief: 0, ke_hoach_mkt: 0, tim_si: 0, atelier_tao: false
  }, raw.message);
  const user = ghi('frappe.auth.get_logged_user', {}, {message:'thu.nghiem@vagabond.thu'}).message;
  k.danh_muc = Object.fromEntries(ghi('vagabond.khung.ds.danh_ba', {}, {message:DANH_MUC}).message.map(o=>[o.ma,o.ten]));
  const context = Object.fromEntries(['quyen_nen','cham_cong','ho_so_nv','brief','ke_hoach_mkt','tim_si','atelier_tao','danh_muc'].map(f=>[f,k[f]]));
  const key = JSON.stringify([k.vai,context,user]);
  if (!nhoQuyen.has(key)) nhoQuyen.set(key, quyenPython.tinh(k.vai,context).ma);
  k.o_trang_chu = {user, quyen_nen:k.quyen_nen, brief:k.brief, ke_hoach_mkt:k.ke_hoach_mkt, tim_si:k.tim_si, vai:k.vai, ma:nhoQuyen.get(key), danh_muc:k.danh_muc,
    cham_cong:k.cham_cong, ho_so_nv:k.ho_so_nv, loi:k.cham_cong === null};
  // Cảnh cũ có thể sửa KD.message sau khi lấy: không làm bẩn bộ nhớ vai/cảnh khác.
  // Chỉ cảnh B2a khai phiên bản hiệu lực mới thay tập ô. Không lấy lại
  // user/vai/ngữ cảnh từ snapshot boot cũ của các cảnh trước.
  const active = raw.message.o_trang_chu;
  if (active && active.hieu_luc) {
    k.o_trang_chu.hieu_luc = active.hieu_luc;
    k.o_trang_chu.ma = active.ma.slice();
  }
  return JSON.parse(JSON.stringify({message:k}));
}
exports.dat = function (o) { ghiDe = o || {}; };
exports.tra = function (duong, than, vai) {
  var m = duong.replace('/api/method/', '');
  if (m === BOOT) return khoiDong(vai, than);
  if (m === 'vagabond.nhan_su.o_duoc_vao') {
    if (m in ghiDe) return ghi(m, than);
    const boot = khoiDong(vai, {});
    return {message:boot && boot.message && boot.message.o_trang_chu};
  }
  if (m in ghiDe) return ghi(m, than);
  if (m === 'frappe.auth.get_logged_user') return { message: 'thu.nghiem@vagabond.thu' };
  if (m === 'frappe.client.get_list' || m === 'frappe.client.get_count' || m === 'vagabond.tim_kiem.tim') {
    if (m === 'frappe.client.get_count') return { message: 0 };
    var dt = than.doctype;
    if (dt === 'Material Request') {
      var loai = '';
      try { loai = (typeof than.filters === 'string' ? JSON.parse(than.filters) : than.filters || {}).material_request_type; } catch (e) { }
      var n = loai === 'Purchase' ? 3 : loai === 'Material Transfer' ? 2 : 12;
      var ds = []; for (var i = 0; i < n; i++) ds.push({ name: 'YC-' + i });
      return { message: ds };
    }
    if (dt === 'Payment Entry') return { message: [{ name: 'APP-1', party_type: 'Supplier' }, { name: 'APP-2', party_type: 'Supplier' }] };
    return { message: [] };
  }
  if (m === 'frappe.client.get' || m === 'frappe.client.get_value') return { message: {} };
  if (m === 'vagabond.khung.ds.danh_ba') return { message: JSON.parse(JSON.stringify(DANH_MUC)) };
  if (m === 'vagabond.viec_can_lam.danh_sach') return { message: { ds: [], tong: 0 } };
  if (m === 'vagabond.viec_tu_dong.ds') return { message: { viec: [], nhat_ky: [], duoc_sua: 1 } };
  return undefined;
};
