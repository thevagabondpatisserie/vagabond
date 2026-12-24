"""Ca kiểm v957: tăng ca. Phần thuần và luật duyệt với bản giả; màn chạy trong hanh_vi/cham_cong_703.js; gửi, duyệt,
bảng công trên ERPNext thật ở kiem_that/thu_tang_ca_957.py. Dữ liệu giả."""

import collections
import glob
import os
import re
from unittest.mock import patch

from vagabond import cham_cong as cc
from vagabond import tang_ca as tc
from vagabond import yeu_cau_ns as yc
from vagabond.khung.kiem_thu.nen import ca, dung, la

D = cc.frappe._dict


def _cd(**k):
	cd = cc.lay_cai_dat({})
	cd.update(dict({"tang_ca": 1}, **k))
	return cd


def _r(ra=None, **k):
	return D(dict({"name": "L1", "ngay": "2026-12-15", "gio_vao": "14:00", "gio_ra": "22:00", "nghi_giua": 0, "can_ra": 1, "he_so": 1, "phat_sinh": 0, "trang_thai": cc.DA_GUI,
		"nhan_vien": "E1", "ho_ten": "Mẫu", "bo_phan": "BP1", "diem": "d1", "vao_luc": "2026-12-15 13:55:00", "ra_luc": ra}, **k))


@ca("v957 số phút ở lại: tính từ giờ hết ca, qua nửa đêm, theo giờ quản lý sửa, tối đa 10 giờ (v1022); Ca phát sinh và ca chưa chấm ra không có")
def _o_lai():
	la("23:47", tc.phut_o_lai(_r("2026-12-15 23:47:00"), _cd()), 107)
	la("tròn xuống 15 phút", [tc.lam_tron(p) for p in (107, 29, 14, 240)], [105, 15, 0, 240])
	la("qua nửa đêm", tc.phut_o_lai(_r("2026-12-16 00:30:00"), _cd()), 150)
	la("ca qua đêm", tc.phut_o_lai(_r("2026-12-16 03:00:00", gio_ra="02:00"), _cd()), 60)
	la("7 giờ, tối đa 10 giờ", [tc.phut_o_lai(_r("2026-12-16 %s:00" % x), _cd()) for x in ("05:00", "09:00")], [420, 600])
	la("giờ sửa đè giờ chấm", tc.phut_o_lai(_r("2026-12-15 23:47:00", sua_ra="2026-12-15 22:20:00"), _cd()), 20)
	la("vào sau giờ hết ca (Codex 955): chỉ tính từ giờ vào", tc.phut_o_lai(_r("2026-12-15 23:45:00", sua_vao="2026-12-15 23:00:00", sua_ra="2026-12-15 23:45:00"), _cd()), 45)
	la("ra sớm, chưa ra, phát sinh", [tc.phut_o_lai(r, _cd()) for r in (_r("2026-12-15 21:00:00"), _r(), _r("2026-12-15 23:47:00", phat_sinh=1))], [0, 0, 0])


@ca("v957 mức tháng: đúng 20 giờ người phụ trách duyệt, hơn 20 tới đúng 40 giờ Kế toán duyệt, quá 40 không gửi được; quá 200 giờ một năm cũng không")
def _muc():
	la("mốc", [tc.cap_duyet(da, 15) for da in (0, 20 * 60 - 15, 20 * 60, 40 * 60 - 15, 40 * 60)], [1, 1, 2, 2, 0])
	la("còn gửi được", (tc.con_xin(39 * 60, 39 * 60), tc.con_xin(0, 199 * 60), tc.con_xin(41 * 60, 0)), (60, 60, 0))
	la("gửi được", tc.loi_gui(60, 60, 39 * 60, 39 * 60, "Khách đông"), "")

	def co(chu, *a):
		dung(chu, chu in tc.loi_gui(*a))
	co("thêm 1 giờ 15 phút là quá mức 40 giờ", 75, 80, 39 * 60, 39 * 60, "x")
	co("Năm nay đã có 199 giờ", 75, 80, 0, 199 * 60, "x")
	co("trễ từ 30 phút", 15, 29, 0, 0, "x")
	co("ở lại 1 giờ 47 phút", 120, 107, 0, 0, "x")
	co("bước 15 phút", 20, 107, 0, 0, "x")
	co("bước 15 phút", 0, 107, 0, 0, "x")
	co("Chọn số phút", None, 107, 0, 0, "x")
	co("Ghi lý do", 30, 107, 0, 0, "  ")


@ca("v957 hệ số: ngày thường 1,5; đủ 6 ngày trước đó trong tuần thì 2; ngày lễ có sẵn của năm và ngày thêm trong Cài đặt là 3, ngày đã bỏ thì không, kể cả khi là ngày thứ bảy")
def _he_so():
	la("thường", [tc.he_so_ngay("2026-12-15", [], n) for n in (0, 5, 6)], [1.5, 1.5, 2.0])
	la("ngày thêm, ngày bỏ", [tc.he_so_ngay(d, ["2027-02-09"], 6, ["2027-02-04"]) for d in ("2027-02-09", "2027-02-04", "2027-02-05", "2027-02-10")], [3.0, 2.0, 3.0, 2.0])
	la("ngày đã thêm từ trước, nay có sẵn, bị bỏ thì không còn là lễ (Codex 943)", tc.la_le("2027-02-04", ["2027-02-04"], ["2027-02-04"]), False)
	la("cài đặt giữ ngày hợp lệ, bỏ trùng", cc.kiem_cai_dat({"tang_ca": 1, "ngay_le": ["2027-02-07", "2027-02-06", "2027-02-06", "hỏng", None]}, {})[1]["ngay_le"], ["2027-02-06", "2027-02-07"])
	la("ngày bỏ cũng vậy", (cc.kiem_cai_dat({"bo_le": ["2027-02-04", "x"]}, {})[1]["bo_le"], cc.lay_cai_dat({})["bo_le"], cc.lay_cai_dat({"bo_le": ["2027-02-04"]})["bo_le"]), (["2027-02-04"], [], ["2027-02-04"]))
	la("màn khác lưu không làm mất", cc.kiem_cai_dat({"dang_ky_ca": 1}, {"tang_ca": 1, "ngay_le": ["2027-02-06"]})[1]["ngay_le"], ["2027-02-06"])
	la("mặc định tắt", (cc.lay_cai_dat({})["tang_ca"], cc.lay_cai_dat({"tang_ca": 1})["tang_ca"]), (0, 1))


@ca("v957 bật thì chấm ra được khi ở lại làm thêm mà không thành Ca phát sinh; tới giờ ca kế tiếp thì thôi nới; tắt thì như cũ")
def _cham_ra():
	a = _r()
	b = _r(name="L2", ngay="2026-12-16", gio_vao="00:30", gio_ra="06:00", vao_luc=None)

	def viec(ds, luc, **k):
		v, r, _n = cc.chon_ca_cham(ds, "2026-12-%s:00" % luc, _cd(**k))
		return v, r and r["name"]
	la("sau 3 giờ", viec([a], "16 01:00"), ("ra", "L1"))
	la("tới 4 giờ sáng, rồi quá (v1022)", [viec([a], x) for x in ("16 04:00", "16 04:01")], [("ra", "L1"), ("phat_sinh", None)])
	la("tắt", viec([a], "16 01:00", tang_ca=0), ("phat_sinh", None))
	la("ca sau đã mở chấm vào", viec([a, b], "16 00:15"), ("vao", "L2"))
	la("ca sau đã vào rồi thì không vướng", viec([a, dict(b, vao_luc="2026-12-16 00:20:00", ra_luc="2026-12-16 00:40:00")], "16 01:10"), ("ra", "L1"))
	la("đang làm thêm, chưa phải Quên chấm ra", [cc.tinh_ca(a, _cd(tang_ca=t), "2026-12-16 00:30:00")["k"] == "quen_ra" for t in (1, 0)], [False, True])


@ca("v957 vào bảng công: chỉ phần đã duyệt và thật sự ở lại, cột riêng theo hệ số, không cộng vào công, giờ công; người không có tăng ca để trống")
def _bang_cong():
	r = _r("2026-12-15 23:47:00", ten_ca="Ca Tối")
	la("đủ", tc.tinh(r, _cd(), {"phut": 105, "he_so": 1.5}), {"tc_phut": 105, "tc_he_so": 1.5})
	la("giờ ra bị sửa ngắn lại", tc.tinh(_r("2026-12-15 23:47:00", sua_ra="2026-12-15 22:20:00"), _cd(), {"phut": 105, "he_so": 1.5}), {"tc_phut": 20, "tc_he_so": 1.5})
	la("chưa duyệt", tc.tinh(r, _cd(), None), {})
	with patch.object(cc, "_nghi_va_xin", lambda m: {"L1": {"tang_ca": {"phut": 105, "he_so": 1.5}}, "L2": {"tang_ca": {"phut": 60, "he_so": 3}}, "L3": {"nghi": "Phép", "tang_ca": {"phut": 60, "he_so": 3}}}):
		ds = [t for _r0, t in cc.tinh_nhieu([r, _r("2026-12-15 23:47:00", name="L2"), _r("2026-12-15 23:47:00", name="L3"), _r("2026-12-15 23:47:00", name="L4")], _cd(), cc.luc("2026-12-16 10:00:00"))]
	t, khong = cc.tong_hop(ds), cc.tong_hop([{k: v for k, v in x.items() if not k.startswith("tc_")} for x in ds])
	la("giờ theo hệ số", (t.get("tc_15"), t.get("tc_20"), t.get("tc_30")), (1.75, None, 1.0))
	la("công và giờ công không đổi", (t["cong"], t["gio"]), (khong["cong"], khong["gio"]))
	la("cột cuối tệp xuất", [c for c, _k in cc.COT_XUAT][-3:], ["Giờ tăng ca hệ số 1,5", "Giờ tăng ca hệ số 2", "Giờ tăng ca hệ số 3"])


@ca("v957 các phần của /bep ghép chung một khối: không hai phần nào cùng khai một tên hàm (hàm tăng ca từng đè hàm đếm việc của trang chủ, ca kiểm từng phần không thấy)")
def _trung_ten():
	thay = collections.defaultdict(set)
	for p in glob.glob(os.path.join(os.path.dirname(cc.__file__), "public", "js", "bep", "*.js")):
		with open(p, encoding="utf-8") as f:
			for m in re.finditer(r"^(?:async )?function (\w+)\(", f.read(), re.M):
				thay[m.group(1)].add(os.path.basename(p))
	dung("đọc được các phần", len(thay) > 1000)
	# flt0 có từ trước, hai bản làm cùng một việc.
	la("trùng", sorted(k for k, v in thay.items() if len(v) > 1), ["flt0"])


@ca("v957 ngày lễ điền sẵn theo từng năm: 2026 có 12 ngày, 2027 có 13 ngày; 27/7 chỉ từ 2027, 24/11 từ 2026; năm chưa có thông báo thì chỉ có ngày cố định và báo thiếu")
def _le_nam():
	def ds(n):
		return " ".join(x["ngay"][5:] for x in tc.le_cua_nam(n))
	la("2026", ds(2026), "01-01 02-16 02-17 02-18 02-19 02-20 04-26 04-30 05-01 09-01 09-02 11-24")
	la("2027", ds(2027), "01-01 02-04 02-05 02-06 02-07 02-08 04-16 04-30 05-01 07-27 09-02 09-03 11-24")
	la("2028 và 2025", (ds(2028), ds(2025)), ("01-01 04-30 05-01 07-27 09-02 11-24", "01-01 04-30 05-01 09-02"))
	la("màn", [(x["nam"], x["du"], len(x["ds"])) for x in tc.le_cho_man("2026-12-31") + tc.le_cho_man("2027-01-01")], [(2026, 1, 12), (2027, 1, 13), (2027, 1, 13), (2028, 0, 6)])


@ca("v957 (Codex 943) bị từ chối thì gửi lại được: mục Gần đây hiện Từ chối kèm nút gửi, thẻ hỏi không hiện lại; đang chờ hay đã duyệt thì chặn gửi trùng")
def _gui_lai():
	r = _r("2026-12-15 23:47:00", ten_ca="Ca Tối")

	def man(*ds):
		co = [D(lich_ca="L1", so_phut=105, trang_thai=t) for t in ds]
		with patch.object(cc, "_hom_nay", lambda: cc.ngay("2026-12-15")), patch.object(tc, "_ky_khoa", lambda d: False), patch.object(tc, "_da_dung", lambda *a, **k: (0, 0)), \
				patch.object(tc.frappe, "get_all", lambda *a, **k: co, create=True):
			kq = tc.cho_man(D(nhan_vien="E1"), [r], _cd())
		return [(x["ma"], x["khong"]) for x in kq["ds"]], kq["gui"].get("L1")
	la("chưa gửi", man(), ([("L1", 0)], None))
	la("chờ duyệt", man(yc.CHO_DUYET), ([], "Tăng ca 1 giờ 45 phút: chờ duyệt"))
	la("từ chối", man(yc.TU_CHOI), ([("L1", 1)], "Tăng ca 1 giờ 45 phút: từ chối"))
	la("từ chối rồi gửi lại", man(yc.TU_CHOI, yc.CHO_DUYET), ([], "Tăng ca 1 giờ 45 phút: chờ duyệt"))


KT, GD, PT = {"Accounts Manager"}, {"Giám đốc"}, {"Employee"}


@ca("v957 ai duyệt: trên 20 giờ chỉ Kế toán; giám đốc không bị nhắc trừ khi tự phụ trách bộ phận; loại khác như cũ; không tự duyệt")
def _quyen():
	la("cấp 2", [yc._quyen_kt({"loai": "tang_ca", "trang_thai": yc.CHO_CAP_2}, v, True) for v in (KT, GD, KT | GD)], [True, False, True])
	la("cấp 1 và loại khác", [yc._quyen_kt({"loai": l, "trang_thai": t}, GD, True) for l, t in (("tang_ca", yc.CHO_DUYET), ("nghi", yc.CHO_CAP_2))], [True, True])
	r = {"loai": "tang_ca", "trang_thai": yc.CHO_DUYET, "bo_phan": "BP1", "diem": "d1"}
	with patch.object(cc, "_cd", lambda: {"bo_phan": {"BP1": {"phu_trach": ["gd@example.com"]}}, "diem": []}):
		la("nhắc", [yc._khong_nhac_gd(r, GD, "khac@example.com"), yc._khong_nhac_gd(r, GD, "gd@example.com"), yc._khong_nhac_gd(dict(r, loai="nghi"), GD, "khac@example.com"), yc._khong_nhac_gd(r, KT, "khac@example.com")],
			[True, False, False, False])


@ca("v957 lúc duyệt tính lại mức sau khi khoá: tháng đã quá 20 giờ thì người phụ trách bấm là chuyển Kế toán, Kế toán bấm một lần là xong; quá 40 giờ, giờ ra bị sửa, kỳ đã khoá thì chặn")
def _duyet():
	viec = []

	def bam(vai, thang, ra="2026-12-15 23:47:00", khoa=False, tt=yc.CHO_DUYET, nam=None):
		viec.clear()
		doc = D(name="Y1", loai="tang_ca", nhan_vien="E1", ngay="2026-12-15", lich_ca="L1", so_phut=60, trang_thai=tt, cap_can=1, he_so=0)

		def da_dung(*a, **k):
			viec.append(("dem", k.get("khoa"), k.get("bo"), k.get("cho")))
			return thang, thang if nam is None else nam
		with patch.object(cc, "_cd", _cd), patch.object(cc, "_vai", lambda: vai), patch.object(cc, "dong_lich", lambda loc: [_r(ra)] if "name" in loc else []), \
				patch.object(tc, "_khoa_nguoi", lambda nv: viec.append("khoa")), patch.object(tc, "_ky_khoa", lambda d: khoa), patch.object(tc, "_da_dung", da_dung):
			try:
				return tc.khi_duyet(doc, yc.DA_DUYET), doc.he_so
			except Exception as e:
				return str(e)
	la("dưới 20", bam(PT, 19 * 60), (yc.DA_DUYET, 1.5))
	la("khoá người rồi mới đếm có khoá, không tính chính nó", viec, ["khoa", ("dem", True, "Y1", False)])
	la("quá 20, người phụ trách", bam(PT, 19 * 60 + 15)[0], yc.CHO_CAP_2)
	la("quá 20, Kế toán", (bam(KT, 19 * 60 + 15)[0], bam(KT, 30 * 60, tt=yc.CHO_CAP_2)[0]), (yc.DA_DUYET, yc.DA_DUYET))
	dung("quá 40", "40 giờ một tháng" in bam(KT, 39 * 60 + 15))
	dung("quá 200", "200 giờ một năm" in bam(KT, 0, nam=199 * 60 + 15))
	dung("giờ ra bị sửa", "chỉ ở lại 30 phút" in bam(PT, 0, ra="2026-12-15 22:40:00"))
	dung("kỳ đã khoá", "đã khoá" in bam(PT, 0, khoa=True))
	la("chữ trên thẻ", tc.tom_tat(D(so_phut=105, he_so=1.5, gio_ra="23:47")), "Làm thêm 1 giờ 45 phút, hệ số 1,5, chấm ra 23:47")
