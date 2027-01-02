"""v802 tin VIỆC CẦN LÀM và màn Việc được nhắc trên ERPNext THẬT (Codex #755 P1).

Tầng khung chốt phép thuần (soạn tin, chia lô, khoá, lọc trên bản giả). Tầng này hỏi điều bản giả không
trả lời được:
- quyền xem tập việc qua link chuyển tiếp: người ngoài ca, quản lý ngoài phạm vi, kho không phụ trách chỉ
  thấy con số ẩn, không thấy tên việc hay phiếu; người trong ca, quản lý đúng phạm vi, kho nhận thấy đúng;
- chống trùng trên sổ tin thật (Vagabond Tin Kenh): lịch chạy lại, kể cả khi dấu "đã nhắc" bị gỡ, không ghi
  thêm dòng tin;
- kiểm lại ngay trước khi gửi: việc xong một phần thì tin soạn lại chỉ còn phần chưa làm; ca huỷ hết người
  hay phiếu đã xác nhận nhận thì bỏ tin.

Luật bench #592: dữ liệu giả, mã ngẫu nhiên, điểm lưu của nen.py. Người, lịch, việc, kho, món, phiếu do chính
ca tạo; điểm làm giả "d-kt"; nhóm Zalo là khối giả truyền qua patch (mã chat "kt-..."), không đọc, không ghi
Cài đặt thật. kenh_zalo.bao chỉ ghi dòng sổ (không xếp hàng đợi, không gửi; cờ vagabond_kiem_that vẫn bật nên
mọi đường ra Zalo khác vẫn im). Việc nền nhận đúng danh sách của ca (chi_ma).
"""

import datetime
import json
import uuid
from contextlib import ExitStack
from unittest.mock import patch

import frappe

from vagabond import cham_cong as cc
from vagabond import cong_viec as cv
from vagabond import ho_so_nhan_su as hs_m
from vagabond import kenh_zalo
from vagabond import nhac_viec
from vagabond import nhan_dieu_chuyen
from vagabond import tin_kho
from vagabond import xuat_kho
from vagabond.khung.kiem_that import nen
from vagabond.khung.kiem_that import thu_tra_thieu_639 as t639
from vagabond.khung.kiem_that.nen import ca, dung, khong_nem, la
from vagabond.khung.kiem_that.thu_cham_cong_703 import _cd_ca, _chuyen
from vagabond.khung.kiem_that.thu_cong_viec_752 import _gui, _viec

DT_TIN = "Vagabond Tin Kenh"


def _cv_nhac():
	"""Khối công việc giả: ca sáng kiểm thử, hai việc chung, nhắc trước hạn 30 phút."""
	q = {"ma": "q-nh", "ten": "Đóng ca kiểm thử", "viec": [{"ma": "v-den", "ten": "Tắt đèn kiểm thử", "bang_chung": ""},
		{"ma": "v-ban", "ten": "Lau bàn kiểm thử", "bang_chung": ""}], "doi_tuong": "ca", "gia_tri": ["sang-kt"], "cach": "chung",
		"diem": [], "lap": "ngay", "thu": [], "ngay": "", "tu": "", "den": "", "chan_ra": 0, "cho_muon": 1, "phat_muon": 0, "tien_muon": 0,
		"phat_khong": 0, "tien_khong": 0, "chi_khi_vao": 0, "nhac_phut": 30, "hoat_dong": 1, "tu_ngay": "", "tu_luc": ""}
	return cv.lay_cai_dat({"cai_dat": {"bao_khong": 0}, "quy_tac": [q], "mau": []})


def _nhom(chat):
	return [{"bat": 1, "chat_id": chat, "ten_nhom": "Nhóm kiểm thử", "tin_nhan": "ns_viec_nhac, kho_chuyen_chua_nhan"}]


def _bao_so(loai, chu_de, tieu_de, dong=None, **kw):
	"""Thay kenh_zalo.bao trong ca: ghi dòng sổ thật qua _ghi_hop_thu (khoá chống trùng thật của doctype),
	KHÔNG xếp hàng đợi gửi."""
	tin = {"loai": loai, "chu_de": chu_de, "tieu_de": tieu_de, "dong": list(dong or [])}
	for k in ("link", "khoa", "nguoi", "han", "kiem", "nguon", "ma_tin", "noi_dung", "anh", "dau", "chi_chat", "chi_app"):
		tin[k] = kw.get(k)
	ten = kenh_zalo._ghi_hop_thu(tin)
	if tin.get("co_chuong"):
		nen._DA_TAO.append((DT_TIN, kenh_zalo.khoa_tin(kw.get("khoa"), "app")))
		if kw.get("vet") is not None:
			kw["vet"]["chuong"] = 1
	for t in ten:
		nen._DA_TAO.append((DT_TIN, t))
	return ten


def _kenh(st, chat):
	st.enter_context(patch.object(kenh_zalo, "bao", _bao_so))
	st.enter_context(patch.object(kenh_zalo, "_cac_nhom", lambda: _nhom(chat)))
	st.enter_context(patch.object(kenh_zalo, "_bat", lambda: 1))


def _dong_tin(chat):
	return frappe.get_all(DT_TIN, filters={"chat_id": chat}, fields=["name", "kiem", "nguon", "noi_dung", "ma_tin", "trang_thai"],
		order_by="creation asc", limit_page_length=0)


def _dong_phieu(phieu):
	"""v1420: dòng sổ tin nhắc nhận hàng của đúng phiếu trong ca (tin chỉ trong app nên không có mã chat)."""
	return frappe.get_all(DT_TIN, filters={"ma_tin": "kho_chuyen_chua_nhan", "nguon": phieu},
		fields=["name", "kiem", "nguon", "noi_dung", "ma_tin", "trang_thai", "chat_id"], order_by="creation asc", limit_page_length=0)


def _ho(hs):
	return frappe._dict(frappe.db.get_value(hs_m.DT, hs, ["name", "nhan_vien", "ho_ten", "bo_phan", "loai_nv"], as_dict=True))


@ca("v802 Việc cần làm trên ERPNext thật: một tin cho hai việc cùng ca; chạy lại (kể cả khi gỡ dấu đã nhắc) không thêm tin; "
	"link chuyển tiếp: người ngoài ca và quản lý ngoài phạm vi chỉ thấy số ẩn; xong một việc thì tin soạn lại còn một; huỷ ca thì bỏ tin")
def _viec_ca():
	tag = uuid.uuid4().hex[:6]
	chat = "kt-%s" % tag
	hs, nv, bp, _t, _d = _chuyen(tag)
	hs2, _nv2, _bp2, _t2, _d2 = _chuyen(tag + "x")
	ho, ho2 = _ho(hs[0]), _ho(hs2[0])
	cd = _cd_ca("203.0.113.%d" % (int(tag[:2], 16) % 200 + 1))
	cvc = _cv_nhac()
	nay = str(frappe.utils.getdate(frappe.utils.nowdate()))
	tin_that = frappe.db.count(DT_TIN, {"chat_id": ["!=", chat]})
	viec_that = frappe.db.count(cv.DT, {"diem": ["!=", "d-kt"]})
	# Phạm vi quản lý: (tất cả, bộ phận, điểm) như cham_cong.quan_ly_cua.
	ai = {"toi": ho, "ql": True, "pv": (True, set(), set())}  # xếp, gửi lịch cần quyền quản lý; bước 3 tắt
	with ExitStack() as st:
		st.enter_context(patch.object(cc, "_cd", lambda: cd))
		st.enter_context(patch.object(cc, "toi", lambda: ai["toi"]))
		st.enter_context(patch.object(cc, "la_quan_ly", lambda *a, **k: ai["ql"]))
		st.enter_context(patch.object(cc, "quan_ly_cua", lambda *a, **k: ai["pv"]))
		st.enter_context(patch.object(cv, "cai_dat", lambda: cvc))
		_kenh(st, chat)
		a = cc._xep_them(nay, "sang-kt", nv[0], "d-kt")["ma"]
		nen._DA_TAO.append((cc.DT_LICH, a))
		_gui(nay, bp, [a])
		la("dựng hai việc", cv.dam_bao(cc.dong_lich({"name": a}), cvc), 2)
		v = _viec([a])
		ma = sorted(x.name for x in v.values())
		han = frappe.db.get_value(cv.DT, ma[0], "han_den")
		dung("việc có hạn để nhắc", bool(han))
		bg = frappe.utils.get_datetime(han) - datetime.timedelta(minutes=20)
		st.enter_context(patch.object(cc, "_bay_gio", lambda: bg))

		# 1. Nhắc lần đầu: MỘT tin cho cả hai việc, đúng mẫu, link mở đúng tập.
		la("lần đầu nhắc hai việc", cv.nhac_truoc_han(chi_ma=ma, bay_gio=bg)["nhac"], 2)
		d = _dong_tin(chat)
		la("một dòng tin trên sổ thật", len(d), 1)
		if not d:
			return
		t = d[0]
		la("tin mang mã kiểm lại và đúng tập việc", (t.kiem, t.ma_tin, sorted(nhac_viec.tach_nguon(t.nguon))), ("viec_chua_xong", "ns_viec_nhac", ma))
		dung("tin mở đầu VIỆC CẦN LÀM, có hạn, có link tập: %s" % t.noi_dung[:80],
			t.noi_dung.startswith("VIỆC CẦN LÀM |") and "Trước " in t.noi_dung and "/viec-duoc-nhac?loai=cv" in t.noi_dung)
		la("dấu đã nhắc trên cả hai việc", [frappe.db.get_value(cv.DT, m, "nhac") for m in ma], [1, 1])

		# 2. Lịch chạy lại: không thêm tin. Gỡ dấu (lượt chạy chồng, sửa tay) thì khoá trên sổ vẫn chặn.
		la("chạy lại không nhắc", cv.nhac_truoc_han(chi_ma=ma, bay_gio=bg + datetime.timedelta(minutes=5))["nhac"], 0)
		for m in ma:
			frappe.db.set_value(cv.DT, m, "nhac", 0, update_modified=False)
		cv.nhac_truoc_han(chi_ma=ma, bay_gio=bg)
		la("gỡ dấu rồi chạy lại: sổ vẫn một dòng", len(_dong_tin(chat)), 1)

		# 3. Link chuyển tiếp, quyền xem kiểm trên máy chủ.
		ai["ql"] = False
		kq = cv.tap_nhac(ma, bg)
		la("người trong ca thấy hai việc, mở Chấm công", (len(kq["dong"]), kq["an"], sorted(x["mo"] for x in kq["dong"])), (2, 0, ["cham_cong", "cham_cong"]))
		ai["toi"] = ho2
		kq = nhac_viec.tap("cv", ",".join(ma))
		la("người ngoài ca (link chuyển tiếp) chỉ thấy số ẩn", (kq["dong"], kq["an"], kq["tong"]), ([], 2, 2))
		dung("không lộ tên việc cho người ngoài ca", "kiểm thử" not in json.dumps(kq, ensure_ascii=False, default=str))
		ai["ql"], ai["pv"] = True, (False, set(), {"d-khac-%s" % tag})
		kq = cv.tap_nhac(ma, bg)
		la("quản lý ngoài phạm vi chỉ thấy số ẩn", (kq["dong"], kq["an"]), ([], 2))
		ai["pv"] = (False, set(), {"d-kt"})
		kq = cv.tap_nhac(ma, bg)
		la("quản lý đúng điểm thấy hai việc, mở chi tiết Công việc", (len(kq["dong"]), sorted(x["mo"] for x in kq["dong"]), kq["mo_rong"]["khoa"]),
			(2, ["cv_ct", "cv_ct"], "NSCV"))
		ai["toi"], ai["ql"], ai["pv"] = ho, False, (True, set(), set())

		# 4. Kiểm lại ngay trước khi gửi: xong một việc thì soạn lại còn một.
		cv._danh_dau(ho, v["v-ban"].name, "xong", None, None, None, bay_gio=str(bg))
		r = frappe.db.get_value(DT_TIN, t.name, ["name", "kiem", "nguon", "noi_dung"], as_dict=True)
		moi = kenh_zalo._soan_lai(t.name, r)
		dung("tin soạn lại chỉ còn Tắt đèn: %s" % (moi or "")[:120], bool(moi) and "Tắt đèn kiểm thử" in moi and "Lau bàn kiểm thử" not in moi)
		la("sổ ghi đúng tin sẽ gửi", frappe.db.get_value(DT_TIN, t.name, "noi_dung"), moi)
		dung("còn việc phải nhắc", cv.con_viec_chua_xong(t.nguon))

		# 5. Huỷ ca trước giờ gửi: không còn ai phải làm, tin bị bỏ.
		with patch.object(cc, "_kiem_quan_ly", lambda *a, **k: None):
			cc.xep_bo(a)
		la("dòng lịch đã huỷ", frappe.db.get_value(cc.DT_LICH, a, "trang_thai"), cc.HUY)
		dung("huỷ ca thì không còn việc phải nhắc", not cv.con_viec_chua_xong(t.nguon))
		r = frappe.db.get_value(DT_TIN, t.name, ["name", "kiem", "nguon", "noi_dung"], as_dict=True)
		la("soạn lại trả None để nơi gửi bỏ tin", kenh_zalo._soan_lai(t.name, r), None)
	la("tin thật trên sổ giữ nguyên", frappe.db.count(DT_TIN, {"chat_id": ["!=", chat]}), tin_that)
	la("việc thật trên site giữ nguyên", frappe.db.count(cv.DT, {"diem": ["!=", "d-kt"]}), viec_that)


@ca("v802 hàng chuyển tới chưa xác nhận trên ERPNext thật: một tin cho kho nhận; chạy lại không thêm tin; "
	"link chuyển tiếp: kho không phụ trách chỉ thấy số ẩn; xác nhận nhận xong thì bỏ tin và màn hiện Đã nhận đủ")
def _chuyen_kho():
	tag = uuid.uuid4().hex[:6]
	chat = "kt-%s" % tag
	tin_that = set(frappe.get_all(DT_TIN, pluck="name", limit_page_length=0))
	ct, kho_di, kho_nhan, a, _b = t639._nen()
	t639._nhap(ct, a, kho_di, 2)
	goc = khong_nem("điều chuyển 2 A", lambda: t639._chuyen(ct, [(a, 2)], kho_di, kho_nhan))
	if not goc:
		return
	moc = frappe.utils.get_datetime(frappe.db.get_value("Stock Entry", goc.name, tin_kho.MOC_GHI_SO))
	bg = moc + datetime.timedelta(hours=3)
	kho = {"ds": [kho_nhan]}
	with ExitStack() as st:
		_kenh(st, chat)
		st.enter_context(patch.object(tin_kho, "GIO_BAO_CHUYEN", (0, 24)))
		st.enter_context(patch.object(xuat_kho, "_kho_phu_trach", lambda *x, **k: list(kho["ds"])))
		r0 = tin_kho.nhac_chuyen_chua_nhan(chi_ma=[goc.name], bay_gio=bg) or {}
		la("v1102: kho không phải bấm Đã nhận thì không nhắc", (r0.get("tin"), len(_dong_phieu(goc.name))), (0, 0))
		st.enter_context(patch.object(nhan_dieu_chuyen, "KHO_PHAI_NHAN", (tin_kho.ten_kho(kho_nhan),)))
		r1 = tin_kho.nhac_chuyen_chua_nhan(chi_ma=[goc.name], bay_gio=bg) or {}
		la("lần đầu: một tin cho kho nhận", r1.get("tin"), 1)
		d = _dong_phieu(goc.name)
		la("một dòng tin trên sổ thật", len(d), 1)
		if not d:
			return
		t = d[0]
		la("v1420: nhóm Zalo đang tích tin này vẫn không nhận, tin chỉ trong app", (len(_dong_tin(chat)), t.trang_thai, t.chat_id or ""), (0, "Trong app", ""))
		la("tin mang mã kiểm lại và đúng phiếu", (t.kiem, t.ma_tin, nhac_viec.tach_nguon(t.nguon)), ("dc_chua_nhan", "kho_chuyen_chua_nhan", [goc.name]))
		dung("tin mở đầu VIỆC CẦN LÀM, có link tập: %s" % t.noi_dung[:80],
			t.noi_dung.startswith("VIỆC CẦN LÀM |") and "/viec-duoc-nhac?loai=dc" in t.noi_dung)
		r2 = tin_kho.nhac_chuyen_chua_nhan(chi_ma=[goc.name], bay_gio=bg + datetime.timedelta(hours=1)) or {}
		la("chạy lại một giờ sau: không thêm tin", (r2.get("tin"), len(_dong_phieu(goc.name))), (0, 1))

		kq = nhac_viec.tap("dc", goc.name)
		la("kho nhận thấy phiếu, mở đúng bước Xác nhận", (len(kq["dong"]), kq["an"], [x["mo"] for x in kq["dong"]], [x["k"] for x in kq["dong"]]),
			(1, 0, ["dc_xn"], ["cho"]))
		kho["ds"] = [kho_di]
		kq = nhac_viec.tap("dc", goc.name)
		la("kho không phụ trách (link chuyển tiếp) chỉ thấy số ẩn", (kq["dong"], kq["an"]), ([], 1))
		dung("không lộ tên phiếu cho kho khác", goc.name not in json.dumps(kq, ensure_ascii=False, default=str))
		kho["ds"] = []
		la("chưa khai kho phụ trách", (tin_kho.tap_chua_nhan([goc.name])["chua_khai_kho"], tin_kho.tap_chua_nhan([goc.name])["dong"]), (1, []))
		kho["ds"] = [kho_nhan]

		dung("còn phiếu chưa xác nhận", tin_kho.con_chua_nhan(t.nguon))
		x = khong_nem("xác nhận nhận đủ", lambda: t639._xac_nhan(kho_nhan, goc.name, [{"ma": a, "nhan": 2}]))
		if not x:
			return
		dung("xác nhận xong thì không còn phiếu phải nhắc", not tin_kho.con_chua_nhan(t.nguon))
		r = frappe.db.get_value(DT_TIN, t.name, ["name", "kiem", "nguon", "noi_dung"], as_dict=True)
		la("soạn lại trả None để nơi gửi bỏ tin", kenh_zalo._soan_lai(t.name, r), None)
		kq = nhac_viec.tap("dc", goc.name)
		la("màn hiện Đã nhận đủ, chỉ xem", ([x["k"] for x in kq["dong"]], [x["mo"] for x in kq["dong"]]), (["xong"], ["dc_xem"]))
	con = {r.name: r for r in frappe.get_all(DT_TIN, fields=["name", "chat_id", "trang_thai", "ma_tin"], limit_page_length=0)}
	dung("tin có sẵn trên sổ còn đủ", tin_that <= set(con))
	# v1183: tin "Đã chuyển hàng giữa kho" của phiếu trong ca không nhóm nào nhận thì chỉ nằm ở chuông, không gửi đi đâu.
	la("ngoài nhóm của ca chỉ có tin trong app", {r.trang_thai for n, r in con.items() if n not in tin_that and r.chat_id != chat} - {"Trong app"}, set())
