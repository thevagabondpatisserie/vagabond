# -*- coding: utf-8 -*-
"""v930: tin việc gửi Zalo riêng tới ĐÚNG người giữ việc, không gửi cả bộ phận.

Anh Việt chốt 21/12/2026 ("Duyệt theo khuyên, bắt đầu code", issue #890, luật chung ở
docs/nghiep-vu/bo-tin-theo-vi-tri/00-luat-chung.md). Trước bản này mỗi người nối Zalo
riêng (zalo_rieng.py) nhận MỌI tin của bộ phận mình: hồ sơ của một người lập, cả phòng
Kế toán cùng nhận; tin trả lại lẽ ra tới người lập thì tới kế toán.

Người giữ việc tính theo bậc, nơi phát truyền các bậc vào kenh_zalo.bao(nguoi_giu=...):
- (a) người lập (trả lại, từ chối, đã xong), (b) người đã làm bước trước đúng vai bước
  sau, (c) người giữ mảng khai trong màn Ai đã nhận tin Zalo, (d) cả bộ phận như cũ.
- Mỗi bậc chỉ tính người HỢP LỆ: tài khoản còn bật, còn vai làm bước hiện tại (vai_giu),
  và có Zalo riêng đang nhận loại tin này. Bậc không còn ai hợp lệ thì xuống bậc sau;
  hết bậc thì về (d). Không bao giờ để tin rơi mất.
- Người hợp lệ của bậc được chọn mà chưa nối Zalo thì nhận chuông app (thong_bao.gui).
- Nhóm Zalo đã tích loại tin vẫn nhận như cũ (nhóm không có "người").

Phần THUẦN ở trên (chon, cac_bac, doc_bang, sach_bang) không chạm Frappe.
"""

import json

import frappe

# Khoá lưu bảng người giữ mảng: {mã mảng: [user, ...]}. Lưu ở defaults như đường mở bot
# (zalo_rieng.KHOA_LINK), không thêm doctype.
KHOA = "vgb_nguoi_giu_mang"

# Mã mảng -> (bộ phận tin, tên hiện trên màn, giải thích). Thêm mảng mới ở đây.
MANG = {
	"kt_cong_no": ("Hoá đơn, kế toán", "Công nợ nhà cung cấp",
		"Hồ sơ thanh toán, phiếu trả trước chờ kế toán kiểm, hoá đơn mua vào tắc nhịp."),
	"kt_tien": ("Hoá đơn, kế toán", "Tiền và đối soát",
		"Đề nghị chi chờ hạch toán, hoàn tiền khách, tiền chưa gắn chứng từ, đối soát đối tác."),
	"kt_hoa_don": ("Hoá đơn, kế toán", "Hoá đơn và giá sỉ",
		"Cảnh báo hoá đơn bán ra, giá hợp đồng sỉ chờ duyệt."),
	"bh_menu_web": ("Bán hàng, cửa hàng", "Menu đặt trước trên web",
		"Trước mỗi nửa tháng 7 ngày: nhắc duyệt menu bánh khách đặt trước trên web của nửa tháng tới."),
}

# v940 (bộ tin Kế toán trưởng, docs/nghiep-vu/bo-tin-theo-vi-tri/02): tin kế toán nơi phát KHÔNG tự
# chỉ người giữ thì đi người giữ mảng. Một nguồn: kenh_zalo.bao đọc ở đây, không nơi phát nào tự chép.
# Tin nơi phát đã chỉ người (hồ sơ thanh toán, đề nghị chi) không nằm ở đây.
MANG_CUA_MA = {}
for _m, _ds_ma in (
	("kt_cong_no", ("kt_tra_truoc_erp", "kt_tra_truoc_kiem", "kt_app_da_duyet", "hd_dau_vao")),
	("kt_tien", ("kt_hoan_tien", "kt_hoan_coc_xong", "kt_tien_chua_gan", "kt_hd_mua_thay_the", "kt_tien_ra_chua_gan",
		"kt_nop_nh_chua_khop", "kt_the_onepay", "kt_tnq_phieu", "kt_ds_thu_gia_danh", "kt_ds_thieu_thu",
		"kt_ds_lech_tien", "kt_ds_chua_thay_tien", "kt_ds_phi_cao", "kt_ds_don_thieu_erp", "kt_ds_bill_lech")),
	("kt_hoa_don", ("hd_ket_ghi_so", "hd_don_chua_ghi_so", "hd_hddt_sot", "hd_giu_ngay_cu", "hd_trung",
		"kt_gia_hd_si_cho")),
):
	for _ma in _ds_ma:
		MANG_CUA_MA[_ma] = _m


def mang_cua(ma_tin):
	"""THUẦN: mảng người giữ của một mã tin, hoặc None."""
	return MANG_CUA_MA.get(ma_tin or "")


# Tên phòng hiện trên màn khi mảng chưa chọn ai ("gửi cả phòng Kế toán").
TEN_PHONG = {"Hoá đơn, kế toán": "Kế toán", "Ban giám đốc": "Ban giám đốc", "Bán hàng, cửa hàng": "Bán hàng"}

# Tối đa người trong một mảng (màn chọn nhiều người; chặn dán tay danh sách dài).
TOI_DA_NGUOI = 10


# ------------------------------------------------------------------ THUẦN

def _ds(x):
	"""THUẦN: một user, danh sách user hay None -> danh sách chuỗi sạch, giữ thứ tự, bỏ trùng."""
	if x is None:
		return []
	if isinstance(x, str):
		x = [x]
	ra = []
	for u in x:
		u = str(u or "").strip()
		if u and u not in ra:
			ra.append(u)
	return ra


def cac_bac(nguoi_giu):
	"""THUẦN: chuẩn hoá đối số nguoi_giu của kenh_zalo.bao thành danh sách bậc.

	"u" -> [["u"]]; ["u", "v"] -> [["u", "v"]] (một bậc); [["u"], ["v"]] -> hai bậc.
	Bậc rỗng bị bỏ."""
	if not nguoi_giu:
		return []
	if isinstance(nguoi_giu, str):
		return [[nguoi_giu.strip()]] if nguoi_giu.strip() else []
	if all(isinstance(b, (list, tuple)) for b in nguoi_giu):
		return [b for b in (_ds(b) for b in nguoi_giu) if b]
	b = _ds(nguoi_giu)
	return [b] if b else []


def doc_bang(chuoi):
	"""THUẦN: chuỗi JSON đã lưu -> {mã mảng: [user]}. Hỏng hay mảng lạ thì bỏ, không ném lỗi."""
	try:
		d = json.loads(chuoi) if chuoi else {}
	except Exception:
		return {}
	if not isinstance(d, dict):
		return {}
	return {m: _ds(v)[:TOI_DA_NGUOI] for m, v in d.items() if m in MANG and _ds(v)}


def sach_bang(mang, nguoi, nguoi_hop_le):
	"""THUẦN: kiểm một lần lưu từ màn. Trả (mã mảng, [user]) hoặc ném ValueError có câu cho người.

	nguoi_hop_le: tập user đang bật được phép chọn. Danh sách rỗng là "gửi cả bộ phận"."""
	if mang not in MANG:
		raise ValueError("Mảng việc không có trong danh mục.")
	ds = _ds(nguoi)
	if len(ds) > TOI_DA_NGUOI:
		raise ValueError("Mỗi mảng tối đa %s người." % TOI_DA_NGUOI)
	la = [u for u in ds if u not in nguoi_hop_le]
	if la:
		raise ValueError("Có tài khoản không còn hoạt động hoặc không có trong danh sách nhân viên.")
	return mang, ds


def gom_cua(ma_tin, gop):
	"""THUẦN: mã gom của mã nguồn (tin_gop); mã đã là mã gom hoặc chưa khai thì giữ nguyên."""
	return (gop or {}).get(ma_tin) or ma_tin


def nhan_ca_nhan(n, ma_tin, gop):
	"""THUẦN: dòng Zalo riêng n còn nhận tin gửi đích danh mã này không (chưa tắt loại đó)."""
	if not (n or {}).get("rieng") or not ma_tin:
		return False
	tcn = n.get("tin_ca_nhan") or ()
	return ma_tin in tcn or gom_cua(ma_tin, gop) in tcn


def chon(nhan, rieng, bac, ma_tin, gop):
	"""THUẦN: chọn nơi nhận theo bậc người giữ.

	nhan: các dòng chon_nhom đã chọn theo bộ phận (nhóm Zalo và Zalo riêng của bộ phận).
	rieng: MỌI dòng Zalo riêng đang bật (người đã nối, mọi bộ phận).
	bac: các bậc user ĐÃ lọc hợp lệ (còn bật, còn vai), theo thứ tự ưu tiên.
	Trả (dòng sẽ ghi, user chỉ cần chuông app, chỉ số bậc đã dùng hoặc None).

	- Bậc đầu tiên có ít nhất một người có Zalo riêng đang nhận mã này: gửi Zalo riêng đúng
	  những người đó (dòng mang "nguoi_giu" để lúc gửi kiểm lại theo người, không theo bộ
	  phận), kèm các nhóm Zalo trong nhan; người hợp lệ cùng bậc chưa nối Zalo nhận chuông.
	- Không bậc nào có ai nhận Zalo: giữ nguyên nhan (cả bộ phận), người hợp lệ của bậc đầu
	  nhận chuông để không ai trong bậc ưu tiên bị bỏ quên."""
	nhom = [n for n in (nhan or []) if not n.get("rieng")]
	dau = None
	for i, b in enumerate(bac or []):
		if not b:
			continue
		if dau is None:
			dau = b
		co, chuong = [], []
		for u in b:
			dong = [n for n in (rieng or []) if n.get("user") == u and nhan_ca_nhan(n, ma_tin, gop)]
			if dong:
				for n in dong:
					m = dict(n)
					m["nguoi_giu"] = u
					co.append(m)
			else:
				chuong.append(u)
		if co:
			return nhom + co, chuong, i
	return list(nhan or []), list(dau or []), None


def bac_tu_mang(bang, mang):
	"""THUẦN: bậc (c) từ bảng người giữ mảng; mảng trống hay lạ thì []."""
	return list((bang or {}).get(mang) or []) if mang else []


# ------------------------------------------------------------------ CHẠM HỆ

def doc():
	"""Bảng người giữ mảng đang lưu."""
	try:
		return doc_bang(frappe.defaults.get_global_default(KHOA) or "")
	except Exception:
		return {}


def _hop_le(users, vai):
	"""Lọc user còn bật (System User) và, nếu có vai, còn ít nhất một vai trong `vai`."""
	ds = _ds(users)
	if not ds:
		return []
	bat = set(frappe.get_all("User", filters={"name": ["in", ds], "enabled": 1}, pluck="name"))
	ra = []
	for u in ds:
		if u not in bat:
			continue
		if vai and not (set(vai) & set(frappe.get_roles(u))):
			continue
		ra.append(u)
	return ra


def bac_hop_le(nguoi_giu=None, mang=None, vai=None, tru=None):
	"""Các bậc user hợp lệ: bậc nơi phát truyền vào, rồi bậc người giữ mảng. `tru`: user không
	được nhận (vd người lập không tự duyệt hồ sơ của mình)."""
	bo = set(_ds(tru))
	ra = []
	for b in cac_bac(nguoi_giu) + ([bac_tu_mang(doc(), mang)] if mang else []):
		b = [u for u in _hop_le(b, vai) if u not in bo]
		ra.append(b)
	return ra


def loc_marketing(co_vai, giam_doc):
	"""THUẦN: người làm Marketing nhận tin việc. Tài khoản giám đốc cũng mang vai Marketing thì không nhận, trừ khi
	ngoài họ không còn ai (tin không được rơi mất)."""
	bo = set(giam_doc or [])
	return [u for u in co_vai or [] if u not in bo] or list(co_vai or [])


def nhom_marketing():
	"""v1232 (anh Việt 30/12/2026 "Tắt hết, báo qua app"): nhóm Zalo Sales & Marketing thôi nhận tin máy, nên tin
	Marketing không thuộc riêng ai phải chỉ đích danh từng người có vai Marketing thì điện thoại mới rung."""
	from vagabond import giao_viec
	from vagabond.vai_cua_hang import VAI_MARKETING

	return loc_marketing(giao_viec._nguoi_theo_vai([VAI_MARKETING]), giao_viec._nguoi_theo_vai(["Giám đốc", "AP Giám đốc"]))


def bao_chuong(users, tieu_de, link, khoa, day=None):
	"""Chuông app cho người giữ việc chưa nối Zalo. Gọi SAU commit (chứng từ đã lưu thật).
	day: (tiêu đề, thân) riêng cho tin chỉ để biết, không phải việc tới lượt."""
	if not users:
		return
	from vagabond import thong_bao

	duong = link or "/bep"
	if duong.startswith("http"):
		try:
			from urllib.parse import urlparse

			p = urlparse(duong)
			duong = p.path + (("?" + p.query) if p.query else "")
		except Exception:
			duong = "/bep"
	dau, than = day or ("Việc tới lượt bạn", tieu_de)
	for u in users:
		thong_bao.gui(u, dau, str(than or "")[:120], duong, "giu-" + str(khoa or "")[:40])


# ------------------------------------------------------------------ CỬA NGÕ

def _chi_quan_ly():
	from vagabond import zalo_rieng

	zalo_rieng._xem_danh_sach()


def _sua_duoc():
	r = set(frappe.get_roles())
	return bool(r & {"System Manager", "Giám đốc", "AP Giám đốc"})


@frappe.whitelist()
def danh_sach_mang():
	"""Màn Ai đã nhận tin Zalo, phần Người giữ việc theo mảng."""
	_chi_quan_ly()
	bang = doc()
	ten = {}
	tat_ca = [u for v in bang.values() for u in v]
	if tat_ca:
		ten = {r.name: r.full_name or r.name for r in frappe.get_all("User",
			filters={"name": ["in", tat_ca]}, fields=["name", "full_name"])}
	ra = []
	for m, (bp, t, giai) in MANG.items():
		ra.append({"mang": m, "bo_phan": bp, "phong": TEN_PHONG.get(bp, bp), "ten": t, "giai_thich": giai,
			"nguoi": [{"user": u, "ten": ten.get(u, u)} for u in bang.get(m, [])]})
	return {"ds": ra, "sua": 1 if _sua_duoc() else 0}


@frappe.whitelist(methods=["POST"])
def luu_mang(mang=None, nguoi=None):
	"""Lưu người giữ một mảng. nguoi: JSON danh sách user; rỗng là gửi cả bộ phận."""
	if not _sua_duoc():
		frappe.throw("Chỉ giám đốc hoặc quản trị hệ thống đổi người giữ việc.", frappe.PermissionError)
	if isinstance(nguoi, str):
		try:
			nguoi = json.loads(nguoi) if nguoi.strip() else []
		except Exception:
			frappe.throw("Danh sách người không đọc được.")
	hop_le = set(frappe.get_all("User", filters={"enabled": 1, "user_type": "System User",
		"name": ["not in", ["Administrator", "Guest"]]}, pluck="name"))
	try:
		m, ds = sach_bang(mang, nguoi, hop_le)
	except ValueError as e:
		frappe.throw(str(e))
	# Loại 1 (đọc trước khoá): hai người lưu hai mảng cùng lúc không được làm mất mảng của nhau.
	# Khoá tên; đọc bảng bằng LOCKING READ (for update đọc bản đã commit mới nhất, không theo ảnh
	# chụp đầu giao dịch); ghi; COMMIT rồi mới nhả khoá (Codex #915: nhả trước commit thì người sau
	# lấy được khoá mà vẫn đọc bảng cũ, ghi đè mất mảng vừa lưu).
	if not frappe.db.sql("select get_lock(%s, 10)", (KHOA,))[0][0]:
		frappe.throw("Đang có người sửa người giữ việc. Đợi vài giây rồi bấm lại.")
	try:
		cu = frappe.db.sql("""select defvalue from `tabDefaultValue`
			where parent='__default' and defkey=%s order by modified desc limit 1 for update""", (KHOA,))
		bang = doc_bang(cu[0][0] if cu else "")
		if ds:
			bang[m] = ds
		else:
			bang.pop(m, None)
		frappe.defaults.set_global_default(KHOA, json.dumps(bang, ensure_ascii=False))
		frappe.db.commit()
	finally:
		frappe.db.sql("select release_lock(%s)", (KHOA,))
	return danh_sach_mang()
