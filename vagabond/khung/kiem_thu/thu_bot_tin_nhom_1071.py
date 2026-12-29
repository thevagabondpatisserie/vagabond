# -*- coding: utf-8 -*-
"""v1071 rút 6 loại tin máy khỏi nhóm Zalo nội bộ, giữ đơn web (anh Việt chọn 26/12/2026).

Chốt điều dễ hỏng nhất: tin rút khỏi nhóm phải còn ở chuông trong app; nhóm không nhận thêm
tin nào, không bị để trống ô Tin nhận (trống là nhận tất cả); cảnh báo kẹt ghi sổ không rơi mất
khi chưa có nhóm Kế toán; yêu cầu sản xuất nào tin tổng 20:30 không kịp nêu thì vẫn báo nhóm.
"""

import contextlib
import datetime as dt
import types
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

fr = gia_lap()
if not hasattr(fr.utils, "get_url"):
	fr.utils.get_url = lambda *a, **k: "https://vagabond.test" + (a[0] if a else "")

from vagabond import chuong  # noqa: E402
from vagabond import kenh_zalo as kz  # noqa: E402
from vagabond import tin_banh_co_san as banh  # noqa: E402
from vagabond import tin_gop  # noqa: E402
from vagabond import tin_kho as tk  # noqa: E402


def _nhan(tin_nhan, ma):
	return bool(kz.chon_nhom([{"bat": 1, "chat_id": "c", "tin_nhan": tin_nhan}], *kz.TIN[ma][3:5], ma))


NHOM = [{"name": "quay", "bat": 1, "chat_id": "c1", "tin_nhan": "hd_ket_ghi_so, hd_don_chua_ghi_so, hd_hddt_sot, v6_bh, v8_bh, v14_bh"},
	{"name": "sales", "bat": 1, "chat_id": "c2", "tin_nhan": "hd_ket_ghi_so, hd_don_chua_ghi_so, bh_tiec, bh_don_web_moi"},
	{"name": "ke_toan", "bat": 1, "chat_id": "c3", "tin_nhan": "v1_kt, c1_kt"},
	{"name": "bep", "bat": 1, "chat_id": "c4", "tin_nhan": "v9_bep"},
	{"name": "trong", "bat": 1, "chat_id": "c5", "tin_nhan": ""}]


@ca("v1071 bản vá rút tin: đúng các mã đã chọn, nhóm khác giữ nguyên, không nhóm nào nhận thêm tin; chạy lại không đổi")
def _rut():
	doi = tin_gop.rut_khoi_cac_nhom(NHOM, kz.TIN_GOP)
	la("chỉ nhóm quầy và Sales đổi", sorted(doi), ["quay", "sales"])
	la("Sales còn đơn web và tiệc", doi["sales"], "bh_tiec, bh_don_web_moi")
	bo = set(tin_gop.RUT_KHOI_NHOM + tin_gop.CHI_KE_TOAN)
	for r in NHOM[:2]:
		truoc = {m for m in kz.TIN if _nhan(r["tin_nhan"], m)}
		sau = {m for m in kz.TIN if _nhan(doi[r["name"]], m)}
		la("%s: sau bằng trước trừ các mã rút" % r["name"], sau, truoc - bo)
	moi = [dict(r, tin_nhan=doi.get(r["name"], r["tin_nhan"])) for r in NHOM]
	la("chạy lại không đổi", tin_gop.rut_khoi_cac_nhom(moi, kz.TIN_GOP), {})


@ca("v1071 CỔNG CHẶN: chưa có nhóm Kế toán đang bật thì không rút kẹt ghi sổ; rút không bao giờ để ô Tin nhận trống")
def _rut_an_toan():
	for sua in ({"bat": 0}, {"chat_id": ""}, {"tin_nhan": "v1_kt"}):
		ds = [dict(r, **sua) if r["name"] == "ke_toan" else r for r in NHOM]
		doi = tin_gop.rut_khoi_cac_nhom(ds, kz.TIN_GOP)
		dung("nhóm quầy vẫn nhận kẹt ghi sổ khi %s" % sua, _nhan(doi["quay"], "hd_ket_ghi_so"))
		dung("nhóm Sales không đổi khi %s" % sua, "sales" not in doi)
	la("nhóm chỉ có tin bị rút: giữ nguyên, không thành trống", tin_gop.bo_tin("bh_dat_ban_huy", tin_gop.RUT_KHOI_NHOM, kz.TIN_GOP), None)


@contextlib.contextmanager
def _so(nhom):
	ghi = []

	def doc(d):
		return types.SimpleNamespace(insert=lambda **k: ghi.append(d))
	with um.patch.object(kz, "_cac_nhom", lambda: nhom), um.patch.object(fr, "get_doc", doc, create=True), \
			um.patch.object(fr, "generate_hash", lambda **k: "x", create=True), \
			um.patch.object(kz, "now_datetime", lambda: "2026-12-26 09:00:00"), \
			um.patch.object(fr, "db", types.SimpleNamespace(savepoint=lambda sp: None, rollback=lambda **k: None), create=True):
		yield ghi


def _tin(ma, **k):
	return dict({"loai": "viec", "chu_de": "san_xuat", "tieu_de": "T", "ma_tin": ma, "khoa": "k"}, **k)


NHOM_BEP = {"bat": 1, "chat_id": "n", "ten_nhom": "Bếp", "tin_nhan": "v9_bep"}
RIENG = {"bat": 1, "chat_id": "u", "ten_nhom": "Riêng: A", "tin_nhan": "v9_bep, v8_bh", "rieng": 1}


@ca("v1071 tin rút khỏi nhóm vẫn vào chuông: một dòng Trong app không gửi Zalo; Zalo riêng vẫn gửi nhưng không hiện chuông lần hai")
def _vao_chuong():
	with _so([RIENG]) as ghi:
		ra = kz._ghi_hop_thu(_tin("bh_ban_da_chuyen_khoan"))
	la("dòng chuông rồi dòng riêng", [(d["trang_thai"], d["chat_id"], d["an_chuong"]) for d in ghi], [("Trong app", "", 0), ("Chờ gửi", "u", 1)])
	la("chỉ dòng riêng được xếp gửi", ra, [ghi[1]["name"]])
	la("chuông lọc theo lúc gửi nên phải có giờ", (ghi[0]["luc_gui"], ghi[1]["luc_gui"]), ("2026-12-26 09:00:00", None))
	dung("chuông nhận trạng thái này", kz.TRONG_APP in chuong.DA_GUI)
	with _so([]) as ghi:
		la("không ai nhận Zalo thì kết quả rỗng như cũ", kz._ghi_hop_thu(_tin("bh_dat_ban_huy")), [])
	la("nhưng chuông có tin", [d["trang_thai"] for d in ghi], ["Trong app"])
	with _so([]) as ghi:
		kz._ghi_hop_thu(_tin("bgd_ung_vien_qua_han"))
		kz._ghi_hop_thu(_tin("kho_da_nhap"))
	# v1180 (anh Việt 29/12/2026): tin không nhóm nào nhận thì vào chuông của bộ phận, không để mất.
	la("tin khác không nhóm nào tích thì vào chuông", [d["trang_thai"] for d in ghi], ["Trong app"] * 2)


@ca("v1071 vao_nhom=0: nhóm không nhận, Zalo riêng và chuông vẫn có; vao_nhom=1 thì nhóm nhận, không thêm dòng chuông")
def _vao_nhom():
	with _so([NHOM_BEP, RIENG]) as ghi:
		kz._ghi_hop_thu(_tin("bep_ycsx_moi", vao_nhom=0))
	la("không có dòng nhóm", [d["chat_id"] for d in ghi], ["", "u"])
	with _so([NHOM_BEP, RIENG]) as ghi:
		kz._ghi_hop_thu(_tin("bep_ycsx_moi", vao_nhom=1))
	la("GẤP: nhóm và riêng", [(d["chat_id"], d["an_chuong"]) for d in ghi], [("n", 0), ("u", 0)])


@ca("v1071 yêu cầu sản xuất: báo nhóm ngay khi tin tổng 20:30 không kịp nêu; còn lại chờ tin tổng")
def _ycsx():
	b = lambda can, gio, ngay=26: tk.ycsx_bao_nhom(can, dt.datetime(2026, 12, ngay, *gio))  # noqa: E731
	la("cần hôm nay, đã qua ngày, chưa ghi ngày", [b("2026-12-26", (9, 0)), b("2026-12-25", (9, 0)), b(None, (9, 0))], [True] * 3)
	la("cần ngày mai: trước 20:30 chờ tin tổng, từ 20:30 báo ngay", [b("2026-12-27", (20, 29)), b("2026-12-27", (20, 30))], [False, True])
	la("cần ngày kia dù gửi khuya", b("2026-12-28", (23, 59)), False)
	la("qua năm", b("2027-01-01", (21, 0), 31), True)
	import io
	import os

	hooks = io.open(os.path.join(os.path.dirname(tk.__file__), "hooks.py"), encoding="utf-8").read()
	g, p = tk.GIO_TONG_YCSX.split(":")
	dung("khớp lịch tin tổng", 'setdefault("%d %d * * *", []).append("vagabond.tin_kho.nhac_ycsx_ngay_mai")' % (int(p), int(g)) in hooks)
	for can, vao in (("2026-08-15", 1), ("2026-08-20", 0)):
		goi = []
		mr = type("D", (dict,), {"__getattr__": dict.get, "as_dict": dict.copy})(name="MR", material_request_type="Manufacture", schedule_date=can, items=[])
		with um.patch.object(tk.kenh_zalo, "bao", lambda *a, **k: goi.append(k)), \
				um.patch.object(tk, "now_datetime", lambda: dt.datetime(2026, 8, 15, 9, 0)):
			tk.khi_co_yeu_cau_sx(mr)
		la("hook truyền đúng cho ngày cần %s" % can, [k.get("vao_nhom") for k in goi], [vao])


@ca("v1071 kho: phiếu nhập chờ đếm và hàng chuyển tới chung MỘT tin, 10:00 và 16:00; phiếu đã ghi sổ hay đã xoá thì bỏ")
def _kho():
	con = [{"ma_tin": "kho_nhap_cho_kiem", "noi_dung": kz.soan_tin("viec", "Phiếu nhập chờ kho đếm và ghi sổ", ["Phiếu PNK-GIA-1"], "https://vi-du.test/1"), "anh": ""},
		{"ma_tin": "kho_chuyen_chua_nhan", "noi_dung": "VIỆC CẦN LÀM | Kho Mẫu. Đếm hàng cho phiếu PDC-GIA-1\nMở phiếu để đếm hàng: https://vi-du.test/2", "anh": ""}]
	ra = kz.soan_lo_gom(con, "26/12")
	la("một tin cho cả hai", [x[1] for x in ra], [[0, 1]])
	dung("đủ mã phiếu và đường mở", all(x in ra[0][0] for x in ("PNK-GIA-1", "PDC-GIA-1", "https://vi-du.test/1", "https://vi-du.test/2")))
	for ma in ("kho_nhap_cho_kiem", "kho_chuyen_chua_nhan"):
		la("%s hai lượt" % ma, tin_gop.GIO_GOM[ma], ("10:00", "16:00"))
	dung("tin cần làm ngay của kho không bị giữ", not {"kho_ycdc_moi", "kho_huy_cho_ghi_so", "kho_nhan_thieu_ton"} & set(tin_gop.GIO_GOM))
	for tt, mong in ((0, True), (1, False), (2, False), (None, False)):
		with um.patch.object(fr, "db", types.SimpleNamespace(get_value=lambda *a, **k: tt), create=True):
			la("docstatus %s" % tt, tk.con_cho_dem("PNK-GIA-1"), mong)
	la("mã kiểm khai đúng hàm", kz.DIEU_KIEN["pnk_cho_dem"], "vagabond.tin_kho.con_cho_dem")


@ca("v1071 bánh có sẵn: số đổi liên tục cả ngày vẫn chỉ hai tin, mốc 09:00 và 15:00; bảng có bánh trễ thì gửi lúc có")
def _banh():
	def ngay(tu):
		gui, cu = [], None
		for i in range(8 * 60, 22 * 60, 5):
			b = dt.datetime(2026, 12, 26, i // 60, i % 60)
			if banh.can_gui("v%d" % i, 0 if i < tu else 3, cu, b, gui[-1] if gui else None)[0]:
				gui.append(b)
				cu = "v%d" % i
		return [g.strftime("%H:%M") for g in gui]
	la("cả ngày", ngay(0), ["09:00", "15:00"])
	la("bánh ra lò 10:20", ngay(10 * 60 + 20), ["10:20", "15:00"])


@ca("v1071 đơn web mới vẫn báo từng đơn, gọi món và khách cần trợ giúp vẫn báo ngay")
def _giu():
	for m in ("bh_don_web_moi", "bh_goi_mon_tai_ban", "bh_khach_can_tro_giup", "bh_dat_ban", "bh_dat_ban_sap_toi", "bh_tang_cho_ql"):
		dung(m, m not in tin_gop.GIO_GOM and m not in tin_gop.RUT_KHOI_NHOM and m not in tin_gop.VAN_VAO_CHUONG)
