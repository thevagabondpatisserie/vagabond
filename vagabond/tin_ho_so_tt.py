# -*- coding: utf-8 -*-
"""v930: tin Zalo riêng cho Hồ sơ thanh toán (APP) ở MỌI lần đổi bước.

Anh Việt 21/12/2026 (issue #892, #894, #895): hồ sơ thanh toán làm trên app trước đây không
gửi tin ở bước nào; kế toán và giám đốc chỉ biết khi tự mở app. Bộ tin đã duyệt (mã A1-A5
ở docs/nghiep-vu/bo-tin-theo-vi-tri/02-ke-toan-truong.md, D1 ở 05, M7-M8 ở 04):

| Bước mới | Mã tin | Người giữ (nguoi_giu.py) |
|---|---|---|
| Chờ kế toán | kt_hstt_cho_kiem (A1) | người giữ mảng Công nợ, rồi cả phòng Kế toán; trừ người lập |
| Chờ giám đốc | bgd_hstt_cho_duyet (A2 = D1) | Người có vai AP Giám đốc: MỘT tin gộp 17:00 mỗi ngày (xem dưới) |
| Đã duyệt | kt_hstt_da_duyet (A3) | kế toán đã ký hồ sơ, rồi người giữ mảng Công nợ |
| Từ chối | tm_hstt_tra_lai (A4 = M7) | người lập |
| Đã thanh toán | tm_hstt_da_chi (A5 = M8) | người lập, vào bản tin 22:00 (thư báo NCC máy đã tự gửi) |
| Thư báo NCC chưa gửi được | tm_hstt_thu_loi (A5) | người lập, việc cần làm kèm nút Gửi lại thư |

Một bước, một tin, một người: mỗi bước một khoá chống trùng theo hồ sơ và lần đổi bước.
Mọi tin mở thẳng đúng hồ sơ: /ho-so-thanh-toan?mo=<mã> (19-ho-so-tt.js đọc ?mo=).
Trước khi gửi máy hỏi lại hồ sơ còn ở đúng bước không (DIEU_KIEN hstt_*), đã đi tiếp thì bỏ tin.
Tin cho Thu mua không mang số tiền (luật 7); tin kế toán, giám đốc có số tiền.

TIN GỘP CHO GIÁM ĐỐC (anh Việt chọn 24/12/2026): trước đây mỗi hồ sơ một tin, 30 ngày
134 tin. Nay 17:00 mỗi ngày một tin: bao nhiêu hồ sơ Nên duyệt, Cần xem, Chưa nên duyệt
(cùng kết quả màn Rà hồ sơ chờ duyệt), link mở thẳng màn đó. Không còn hồ sơ chờ thì
không gửi. MỘT ngoại lệ vẫn báo ngay: hồ sơ đã duyệt mà bị đổi tài khoản nhận, vì tiền
có thể đi sai chỗ. Máy KHÔNG tự duyệt.
"""

import frappe
from frappe.utils import cint, flt

TT_NHAP = "Nhap"
TT_CHO_FIN = "Cho ke toan"
TT_CHO_GD = "Cho giam doc"
TT_DA_DUYET = "Da duyet"
TT_DA_TRA = "Da thanh toan"
TT_TU_CHOI = "Tu choi"
TT_HUY = "Huy"

DUONG = "/ho-so-thanh-toan"

VAI_FIN = ("Accounts User", "Accounts Manager", "AP Kiểm soát (FIN)", "System Manager")
VAI_GD = ("AP Giám đốc", "System Manager")

# Tin gộp nêu tên tối đa mấy hồ sơ phải xem; còn lại chỉ đếm.
SO_NEU = 5

LOAI_TEN = {"Hoan ung": "hoàn ứng", "Hoan ung HD": "hoàn ứng có hoá đơn", "TK cong ty": "chi từ tài khoản công ty"}


# ------------------------------------------------------------------ THUẦN

def duong_mo(ma, buoc=""):
	"""THUẦN: đường mở thẳng một hồ sơ trong app. buoc: trạng thái lúc gửi tin; mở ra mà hồ sơ đã
	sang bước khác thì màn ghi rõ ai đã xử lý (19-ho-so-tt.js hsDaQuaBuoc)."""
	from urllib.parse import quote_plus

	return "%s?mo=%s%s" % (DUONG, quote_plus(str(ma or "")), ("&buoc=" + quote_plus(buoc)) if buoc else "")


def tien(v):
	return "{:,.0f}".format(flt(v)).replace(",", ".")


def phai_chuyen(hs):
	"""THUẦN: số tiền ngân hàng phải chuyển. Cùng luật ho_so_tt (v445, Codex #225 R4): số còn lại 0 là 0
	(đã trừ hết tạm ứng), chỉ khi ô còn lại TRỐNG (chưa tính) mới lấy tổng đề nghị."""
	con = hs.get("con_lai")
	return flt(hs.get("tong_tien")) if con is None else flt(con)


def dong_so_tien(hs):
	"""THUẦN: dòng số tiền cho tin kế toán, giám đốc. Có trừ tạm ứng thì ghi cả tổng và số còn phải chuyển."""
	tong = flt(hs.get("tong_tien"))
	con = phai_chuyen(hs)
	if abs(con - tong) < 1:
		return ["Số tiền: %s đ" % tien(tong)]
	return ["Tổng đề nghị: %s đ" % tien(tong), "Còn phải chuyển sau trừ tạm ứng: %s đ" % tien(con)]


def dong_can_chuyen(hs):
	"""THUẦN: dòng cho tin "đã duyệt, chờ chuyển tiền". Còn 0 thì không bảo chuyển khoản."""
	con = phai_chuyen(hs)
	if con < 1:
		return ["Không còn tiền phải chuyển: tạm ứng đã trừ đủ tổng đề nghị %s đ." % tien(hs.get("tong_tien")),
			"Bấm link rồi bấm Ghi nhận đã thanh toán để hoàn tất quyết toán, không chuyển khoản."]
	return ["Số tiền cần chuyển: %s đ" % tien(con),
		"Bấm link, chuyển khoản hoặc thêm vào lô chi, rồi bấm Ghi nhận đã thanh toán."]


def ke_hoach(cu, moi, hs):
	"""THUẦN: tin cần phát khi hồ sơ đổi từ `cu` sang `moi`. hs: dict các ô của hồ sơ
	(name, ncc_ten, loai, tong_tien, con_lai, nguoi_tao, fin_boi, gd_boi, ly_do_tu_choi).
	Trả dict đối số cho kenh_zalo.bao hoặc None (bước không cần báo: nháp, huỷ, đứng yên)."""
	if not moi or moi == cu:
		return None
	ma = hs.get("name") or ""
	ten = hs.get("ncc_ten") or hs.get("ncc") or ""
	loai = LOAI_TEN.get(hs.get("loai") or "", "")
	dau = "Hồ sơ %s%s" % (ma, (" (" + loai + ")") if loai else "")
	dong_tien = dong_so_tien(hs)
	chung = {"link": duong_mo(ma, moi), "nguon": ma, "khoa": "hstt:%s:%s:%s" % (ma, moi, hs.get("lan") or "")}
	lap = hs.get("nguoi_tao") or ""
	if moi == TT_CHO_FIN:
		return dict(chung, loai="viec", chu_de="cong_no", ma_tin="kt_hstt_cho_kiem", kiem="hstt_cho_ke_toan",
			tieu_de="%s chờ kế toán kiểm" % dau,
			dong=["Nhà cung cấp: %s" % ten] + dong_tien + ["Bấm link, kiểm hoá đơn rồi bấm Kế toán duyệt hoặc Từ chối."],
			mang="kt_cong_no", vai_giu=VAI_FIN, tru_giu=[lap])
	if moi == TT_CHO_GD:
		if not hs.get("ky_lai"):
			# Gộp vào tin 17:00 (ke_hoach_gop), không nhắn từng hồ sơ.
			return None
		return dict(chung, loai="viec", chu_de="cong_no", ma_tin="bgd_hstt_cho_duyet", kiem="hstt_cho_giam_doc",
			tieu_de="%s chờ giám đốc duyệt lại (đã đổi tài khoản nhận)" % dau,
			dong=["Nhà cung cấp: %s" % ten] + dong_tien +
				["Tài khoản nhận tiền vừa đổi sau khi giám đốc đã duyệt: kiểm tên, số tài khoản, ngân hàng mới.",
				"Kế toán đã kiểm: %s" % (hs.get("fin_ten") or "chưa ghi"), "Bấm link rồi bấm Giám đốc duyệt hoặc Từ chối."],
			nguoi_giu=[list(hs.get("gd_ds") or [])], vai_giu=VAI_GD, tru_giu=[lap, hs.get("fin_boi") or ""])
	if moi == TT_DA_DUYET:
		return dict(chung, loai="viec", chu_de="cong_no", ma_tin="kt_hstt_da_duyet", kiem="hstt_da_duyet",
			tieu_de="%s giám đốc đã duyệt, chờ chuyển tiền" % dau,
			dong=["Nhà cung cấp: %s" % ten] + dong_can_chuyen(hs),
			nguoi_giu=[[hs.get("fin_boi") or ""]], mang="kt_cong_no", vai_giu=VAI_FIN)
	if moi == TT_TU_CHOI:
		ly = (hs.get("ly_do_tu_choi") or "").strip() or "chưa ghi lý do"
		return dict(chung, loai="viec", chu_de="cong_no", ma_tin="tm_hstt_tra_lai", kiem="hstt_tu_choi",
			tieu_de="%s bị từ chối" % dau,
			dong=["Lý do: %s" % ly, "Nhà cung cấp: %s" % ten, "Bấm link, sửa theo lý do rồi bấm Gửi lại."],
			nguoi_giu=[[lap]])
	if moi == TT_DA_TRA:
		return dict(chung, loai="thong_bao", chu_de="cong_no", ma_tin="tm_hstt_da_chi",
			tieu_de="%s đã chuyển tiền" % dau,
			dong=["Nhà cung cấp: %s" % ten, "Hồ sơ hoàn ứng, không gửi thư cho nhà cung cấp." if (hs.get("loai") or "") in
				("Hoan ung", "Hoan ung HD") else "Máy tự gửi thư báo cho nhà cung cấp; thư chưa đi được thì có tin việc riêng."],
			nguoi_giu=[[lap]])
	return None


def _gon(chu, n=110):
	"""THUẦN: cắt một lý do cho vừa một dòng tin."""
	chu = " ".join(str(chu or "").split())
	return chu if len(chu) <= n else chu[:n - 3].rstrip() + "..."


def ke_hoach_gop(rows, gd_ds, ngay):
	"""THUẦN: một tin gộp cho giám đốc từ kết quả rà `ra_app.ra_het()`. Không còn hồ sơ thì None.

	Hồ sơ phải xem nêu tên, số tiền và lý do đầu, tối đa SO_NEU dòng; hồ sơ Nên duyệt chỉ nêu
	số lượng và tổng tiền vì trên màn có một nút cho cả nhóm."""
	rows = list(rows or [])
	if not rows:
		return None
	nhom = {k: [r for r in rows if r.get("muc") == k] for k in ("Dat", "Can xem", "Bi chan")}
	dong = ["Tổng: %s đ" % tien(sum(flt(r.get("tien")) for r in rows))]
	for k, ten in (("Dat", "Nên duyệt"), ("Can xem", "Cần xem"), ("Bi chan", "Chưa nên duyệt")):
		if nhom[k]:
			dong.append("%s: %d hồ sơ, %s đ" % (ten, len(nhom[k]), tien(sum(flt(r.get("tien")) for r in nhom[k]))))
	phai = nhom["Bi chan"] + nhom["Can xem"]
	for r in phai[:SO_NEU]:
		ly = (r.get("ly") or [{}])[0].get("cau") or "mở hồ sơ để xem"
		dong.append("%s, %s đ: %s" % (_gon(r.get("ten") or r.get("ma"), 40), tien(r.get("tien")), _gon(ly)))
	if len(phai) > SO_NEU:
		dong.append("và %d hồ sơ nữa phải xem" % (len(phai) - SO_NEU))
	dong.append("Bấm link để duyệt cả nhóm Nên duyệt bằng một nút." if nhom["Dat"] else "Bấm link để xem từng hồ sơ.")
	return {"loai": "viec", "chu_de": "cong_no", "ma_tin": "bgd_hstt_cho_duyet", "kiem": "hstt_con_cho_gd",
		"link": DUONG + "?ra=1", "nguon": "cho-giam-doc", "khoa": "hstt_gop:%s" % ngay,
		"tieu_de": "%d hồ sơ thanh toán chờ giám đốc duyệt" % len(rows), "dong": dong,
		"nguoi_giu": [list(gd_ds or [])], "vai_giu": VAI_GD}


def ke_hoach_thu_loi(hs, vi_sao):
	"""THUẦN: tin việc khi thư báo thanh toán chưa gửi được tới nhà cung cấp."""
	ma = hs.get("name") or ""
	return {"loai": "viec", "chu_de": "cong_no", "ma_tin": "tm_hstt_thu_loi", "kiem": "hstt_thu_chua_gui",
		"link": duong_mo(ma), "nguon": ma, "khoa": "hstt_thu:%s" % ma,
		"tieu_de": "%s %s đã chuyển tiền nhưng thư báo chưa gửi" % ("Phiếu trả trước" if hs.get("loai") == "Tra truoc" else "Hồ sơ", ma),
		"dong": ["Nhà cung cấp: %s" % (hs.get("ncc_ten") or hs.get("ncc") or ""),
			"Lý do: %s" % (str(vi_sao or "").strip()[:160] or "chưa rõ"),
			"Bấm link, sửa email nhà cung cấp nếu cần rồi bấm Gửi lại thư."],
		"nguoi_giu": [[hs.get("nguoi_tao") or ""]]}


# ------------------------------------------------------------------ CHẠM HỆ

def _hs(doc):
	g = doc.get if hasattr(doc, "get") else (lambda k, d=None: getattr(doc, k, d))
	ra = {k: g(k) for k in ("name", "loai", "tong_tien", "con_lai", "nguoi_tao", "fin_boi", "gd_boi",
		"ly_do_tu_choi")}
	ra["ncc"] = g("nha_cung_cap") or ""
	ra["ncc_ten"] = g("ten_ncc") or g("ten_nguoi_ung") or ra["ncc"]
	if ra.get("fin_boi"):
		ra["fin_ten"] = frappe.db.get_value("User", ra["fin_boi"], "full_name") or ra["fin_boi"]
	if g("trang_thai") == TT_CHO_GD:
		# Người giữ bước giám đốc: tài khoản mang vai AP Giám đốc (không lấy cả quản trị hệ thống).
		ra["gd_ds"] = _gd_ds()
	# Lần đổi bước: hồ sơ bị từ chối rồi gửi lại thì bước "Chờ kế toán" lần hai phải báo lại,
	# nên khoá mang mốc sửa của chính lần lưu này.
	ra["lan"] = str(g("modified") or "")[:19]
	return ra


def _gd_ds():
	return sorted(set(frappe.get_all("Has Role", filters={"role": "AP Giám đốc", "parenttype": "User"}, pluck="parent")))


def tin_gop_giam_doc():
	"""Lịch 17:00 mỗi ngày (hooks.py): một tin gộp cho giám đốc. Chỉ đọc hồ sơ, không duyệt gì.

	Khoá theo ngày: chạy lại trong ngày không gửi lần hai."""
	from vagabond import ra_app

	try:
		rows = ra_app.ra_het()
	except Exception:
		# Rà hỏng thì vẫn phải báo còn hồ sơ chờ: coi mọi hồ sơ là Cần xem.
		frappe.log_error(frappe.get_traceback(), "tin_ho_so_tt: ra ho so cho tin gop")
		rows = [{"ma": h.name, "ten": h.ten_ncc or h.name, "tien": h.tong_tien, "muc": "Can xem",
			"ly": [{"cau": "chưa rà được, mở hồ sơ để xem"}]}
			for h in frappe.get_all("Vagabond Ho So TT", filters={"trang_thai": TT_CHO_GD},
				fields=["name", "ten_ncc", "tong_tien"], order_by="creation asc", limit_page_length=0)]
	kh = ke_hoach_gop(rows, _gd_ds(), frappe.utils.nowdate())
	if kh:
		_phat(kh)


def bao_doi_buoc(doc):
	"""Gọi từ on_update của Vagabond Ho So TT. Không ném lỗi (trừ lỗi chết giao dịch, kenh_zalo.bao
	tự ném), tin ghi trong cùng giao dịch với hồ sơ."""
	try:
		cu = doc.get_doc_before_save()
		cu_tt = cu.trang_thai if cu else None
		if cu_tt == doc.trang_thai:
			return
		kh = ke_hoach(cu_tt, doc.trang_thai, _hs(doc))
		if kh:
			_phat(kh)
	except Exception as e:
		from vagabond.kenh_zalo import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "tin_ho_so_tt: bao doi buoc loi")


def bao_ky_lai(doc):
	"""Gọi từ ho_so_tt._doi_tk_thi_ky_lai: đổi tài khoản nhận sau khi đã duyệt hạ hồ sơ về Chờ giám đốc
	bằng db_set (không chạy on_update), nên phải báo ở đây. Khoá mang mốc giờ của lần đổi: tin duyệt lần
	trước (cùng bước Chờ giám đốc, cùng mốc sửa vì db_set không đổi modified) không được chặn trùng."""
	try:
		hs = _hs(doc)
		hs["ky_lai"] = 1
		hs["lan"] = "doi_tk:" + str(frappe.utils.now())
		kh = ke_hoach(TT_DA_DUYET, TT_CHO_GD, hs)
		if kh:
			_phat(kh)
	except Exception as e:
		from vagabond.kenh_zalo import chet_giao_dich

		if chet_giao_dich(e):
			raise
		frappe.log_error(frappe.get_traceback(), "tin_ho_so_tt: bao ky lai loi")


def bao_thu_loi(doc, vi_sao):
	"""Gọi khi _tu_gui_thu_bao không gửi được thư (sau commit). Hồ sơ hoàn ứng không có thư."""
	try:
		_phat(ke_hoach_thu_loi(_hs(doc), vi_sao))
		frappe.db.commit()
	except Exception:
		frappe.log_error(frappe.get_traceback(), "tin_ho_so_tt: bao thu loi")


def _phat(kh):
	"""Gửi một tin theo kế hoạch. Mỗi mã một lời gọi viết rõ mã tin (ca v604 dò nơi phát theo mã)."""
	from vagabond import kenh_zalo

	kh = dict(kh)
	m = kh.pop("ma_tin")
	if m == "kt_hstt_cho_kiem":
		return kenh_zalo.bao(ma_tin="kt_hstt_cho_kiem", **kh)
	if m == "bgd_hstt_cho_duyet":
		return kenh_zalo.bao(ma_tin="bgd_hstt_cho_duyet", **kh)
	if m == "kt_hstt_da_duyet":
		return kenh_zalo.bao(ma_tin="kt_hstt_da_duyet", **kh)
	if m == "tm_hstt_tra_lai":
		return kenh_zalo.bao(ma_tin="tm_hstt_tra_lai", **kh)
	if m == "tm_hstt_da_chi":
		return kenh_zalo.bao(ma_tin="tm_hstt_da_chi", **kh)
	if m == "tm_hstt_thu_loi":
		return kenh_zalo.bao(ma_tin="tm_hstt_thu_loi", **kh)
	frappe.log_error("Mã tin hồ sơ lạ: %s" % m, "tin_ho_so_tt: ma tin la")


def _tt(ma):
	return frappe.db.get_value("Vagabond Ho So TT", ma, "trang_thai")


def con_cho_ke_toan(ma):
	return _tt(ma) == TT_CHO_FIN


def con_cho_giam_doc(ma):
	return _tt(ma) == TT_CHO_GD


def con_ho_so_cho_gd(_nguon=None):
	"""Tin gộp: giám đốc đã duyệt hết trước lúc gửi thì bỏ tin."""
	return bool(frappe.db.exists("Vagabond Ho So TT", {"trang_thai": TT_CHO_GD}))


def con_da_duyet(ma):
	return _tt(ma) == TT_DA_DUYET


def con_tu_choi(ma):
	return _tt(ma) == TT_TU_CHOI


def con_thu_chua_gui(ma):
	from vagabond.lo_chi_tra_truoc import la_phieu

	if la_phieu(ma):
		from vagabond.thu_tra_truoc import da_gui

		return ma not in da_gui([ma])
	return not cint(frappe.db.get_value("Vagabond Ho So TT", ma, "email_da_gui"))
