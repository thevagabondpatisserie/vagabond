# -*- coding: utf-8 -*-
"""v923 (#885, anh Việt 20/12/2026 "đã bao nhiêu lần sửa rồi mà vẫn nuốt hết tiền"): rà một lần mọi chỗ
gọi AI. Đo 19-20/12: 20 USD hết trong ~30 giờ, Trả lời khách ăn 85%. Ca chốt:
1. Trần không miễn việc nào; việc tự chạy dừng ở 80% trần, việc người bấm dừng ở đủ trần.
2. Bản vá bật trần mặc định chỉ khi trần tắt và ô số chưa từng điền.
3. Trả lời khách (tư liệu mới tắt, như trên site): bảng món ở phần đầu đọc cache, giống từng byte
   giữa hai hội thoại và hai giờ khác nhau; phần sau chỉ có giờ phút và hội thoại.
4. Gợi ý bật thì tin khách không xếp soạn ngay; lượt quét hẹn của Gợi ý xếp soạn một lần cho cả tràng.
5. Một nguồn: mọi lời gọi mo_hinh_ai.goi trong app truyền viec= có tên trên màn; chỉ mo_hinh_ai biết
   tiêu đề khoá Anthropic (x-api-key), không tệp nào tự gửi tới API.
Dữ liệu trong ca là dữ liệu giả.
"""

import ast
import pathlib
import unittest.mock as um

from vagabond.khung.kiem_thu.nen import Doi, ca, dung, gia_lap, la

gia_lap()

import frappe  # noqa: E402

from vagabond import chi_phi_ai_thuan as T  # noqa: E402

GOC = pathlib.Path(__file__).resolve().parents[3]


@ca("v923 trần: việc tự chạy (trả lời khách, Gợi ý, hồ sơ ứng viên) dừng ở 80%, việc người bấm dừng ở 100%; trần 0 dừng mọi việc; không còn việc miễn trần")
def _tran():
	la("không còn việc miễn trần", sorted(T.UU_TIEN), [])
	la("việc tự chạy", sorted(T.TU_DONG), ["goi_y_sales", "ho_so_ung_vien", "thu_giam_doc", "tra_loi_binh_luan", "tra_loi_danh_gia", "tra_loi_khach", "zalo_giam_doc"])
	for v in T.TU_DONG:
		dung("mã %s có tên trên màn" % v, v in T.TEN_VIEC)
		la("%s dưới 80%% được gọi" % v, T.bi_chan(v, 3.99, 5.0), "")
		dung("%s tới 80%% bị chặn" % v, T.bi_chan(v, 4.0, 5.0) != "")
	cau = T.bi_chan("tra_loi_khach", 4.0, 5.0)
	dung("câu báo nói 80%, nói Sales trả lời tay", "80%" in cau and "Sales trả lời tay" in cau and "Trợ lý trả lời khách" in cau)
	la("việc người bấm ở 4,99 vẫn gọi", T.bi_chan("soan_bai", 4.99, 5.0), "")
	dung("việc người bấm đủ trần thì chặn", "chạm trần 5,00 USD" in T.bi_chan("soan_bai", 5.0, 5.0))
	for v in ("tra_loi_khach", "soan_bai", "doc_tem_may"):
		dung("trần 0 chặn %s" % v, T.bi_chan(v, 0, 0.0) != "")
	la("trần không áp", T.bi_chan("tra_loi_khach", 99, None), "")
	dung("không gạch dài", all(x not in cau for x in ("\u2014", "\u2013")))


@ca("v923 bản vá bật trần mặc định: chỉ khi tắt và ô số trống hay 0; giám đốc đã đặt số rồi tắt thì giữ; đang bật không đụng")
def _mac_dinh():
	for bat, so, mong in ((None, None, True), (0, None, True), ("0", "", True), (0, 0, True), ("0", "0.0", True),
			(0, 7, False), ("0", "2.5", False), (1, 0, False), (1, None, False), ("1", "5", False), (0, "x", False)):
		la("bat=%r so=%r" % (bat, so), T.can_bat_mac_dinh(bat, so), mong)
	la("mức mặc định", T.TRAN_MAC_DINH, 5.0)


@ca("v923 trả lời khách: phần đầu (sổ tay + bảng món) giống từng byte giữa hai lượt; không giờ phút; món theo đúng thứ tự đưa vào")
def _phan_dau():
	from vagabond import hop_thu_tro_ly as TLY

	mon = [Doi(ma="P1", ten="Bánh thử A", gia=100000), Doi(ma="P2", ten="Bánh thử B", gia=250000)]
	a = TLY.phan_dau_cu("Mục giả.", mon)
	b = TLY.phan_dau_cu("Mục giả.", list(mon))
	la("giống từng byte", a, b)
	dung("có sổ tay rồi món", a.index("SỔ TAY") < a.index("MÓN (mã | tên | giá):") < a.index("P1 | Bánh thử A | 100.000 đ"))
	dung("không có giờ", "Hôm nay" not in a)
	dung("chưa có món thì ghi rõ", "(chưa có)" in TLY.phan_dau_cu("", []))


def _soan_hai_luot():
	"""Chạy hop_thu_tro_ly.soan thật (khung giả) hai lần, hai giờ khác nhau, hai hội thoại khác nhau."""
	import datetime as dt
	import json

	from vagabond import hop_thu_tro_ly as TLY
	from vagabond.khung.kiem_thu import thu_tro_ly_810 as C
	from vagabond.khung.kiem_thu import thu_hop_thu_729 as H
	from vagabond.khung.kiem_thu import thu_tro_ly_811 as C11

	goc, goi = H.BAY_GIO, []

	def gia_goi(c_goc, he_thong, nguoi, *a, **k):
		goi.append(nguoi)
		return json.dumps({"tra_loi": "Dạ vâng ạ", "chu_de": "hoi_vi", "can_nguoi": False})

	for phut in (0, 37):
		kho = C._kho("Tự động")
		kho.cd["tl_tu_lieu_moi"] = 0
		kho.cd["so_tay"] = "Mục giả."
		# _soan_ghi đọc BAY_GIO của thu_hop_thu_729 lúc chạy: lượt hai lệch 37 phút.
		with um.patch.object(TLY, "_goi", gia_goi), um.patch.object(H, "BAY_GIO", goc + dt.timedelta(minutes=phut)):
			C11._soan_ghi(kho)
	return goi


@ca("v923 soạn thật: lời gửi AI có bảng món ở phần đầu, phần sau chỉ giờ và hội thoại (ca đỏ trên mã v874)")
def _soan():
	goi = _soan_hai_luot()
	la("hai lần gọi AI", len(goi), 2)
	if len(goi) < 2:
		return
	dung("bảng món ở phần đầu", "MÓN (mã | tên | giá):" in goi[0][0] and "P1 | Panettone Thử" in goi[0][0])
	dung("phần sau không có bảng món", "MÓN (" not in goi[0][1] and "Panettone Thử | " not in goi[0][1])
	dung("phần sau có giờ và hội thoại", "Hôm nay" in goi[0][1] and "HỘI THOẠI" in goi[0][1])
	la("phần đầu hai lượt giống từng byte", goi[0][0], goi[1][0])


@ca("v923 nhịp soạn: Gợi ý bật thì tin khách không xếp soạn ngay; lượt quét hẹn xếp Gợi ý và soạn cho từng hội thoại tới hẹn; trợ lý tắt thì không xếp soạn")
def _nhip():
	from vagabond import hop_thu_goi_y as GY
	from vagabond import hop_thu_khach as hk

	from vagabond.khung.kiem_thu import thu_hop_thu_729 as H

	la("Gợi ý bật: soạn theo hẹn", hk._soan_theo_hen({"goi_y_bat": 1}), True)
	la("Gợi ý tắt: soạn ngay như cũ", hk._soan_theo_hen({"goi_y_bat": 0}), False)
	# Đường thật: tin khách vào qua ghi_tin, đọc việc đã xếp.
	for goi_y, mong in ((1, []), (0, ["vagabond.hop_thu_tro_ly.soan"])):
		kho = H.Kho(dict(H.CD_BAT, tro_ly_bat=1, goi_y_bat=goi_y))
		with H.Moi(kho) as m:
			dung("ghi tin (goi_y_bat=%d)" % goi_y, m.ghi_tin(H._tin_vao(ma="m923-%d" % goi_y)))
		xep = [a[0] if a else k.get("method") for a, k in kho.hang_doi]
		la("ghi_tin goi_y_bat=%d: việc soạn xếp ngay" % goi_y, [x for x in xep if "soan" in str(x)], mong)
	for tro_ly, mong in ((1, ["hop_thu_goi_y_HT-1", "hop_thu_soan_HT-1", "hop_thu_goi_y_HT-2", "hop_thu_soan_HT-2"]),
			(0, ["hop_thu_goi_y_HT-1", "hop_thu_goi_y_HT-2"])):
		xep = []
		with um.patch.object(GY.hop_thu, "cd", lambda: {"goi_y_bat": 1, "tro_ly_bat": tro_ly}), \
				um.patch.object(frappe.db, "sql", lambda *a, **k: [("HT-1", "m1"), ("HT-2", "m2")], create=True), \
				um.patch.object(GY, "nhan_luot", lambda ht, moc: True), \
				um.patch.object(frappe, "enqueue", lambda ham, **k: xep.append((ham, k)), create=True), \
				um.patch.object(frappe, "flags", Doi(), create=True), \
				um.patch.object(GY, "now_datetime", lambda: "2026-12-20 10:00:00"):
			la("tro_ly_bat=%d: số hội thoại" % tro_ly, GY.quet(), 2)
		la("tro_ly_bat=%d: việc xếp" % tro_ly, [k["job_id"] for _h, k in xep], mong)
		dung("tro_ly_bat=%d: soạn đúng hàm, gộp trùng" % tro_ly, all(
			h == "vagabond.hop_thu_tro_ly.soan" and k.get("deduplicate") for h, k in xep if "soan" in k["job_id"]))


def _ten_hang(cay):
	"""Hằng chuỗi cấp mô-đun: TEN = "..."."""
	ra = {}
	for n in cay.body:
		if isinstance(n, ast.Assign) and isinstance(n.value, ast.Constant) and isinstance(n.value.value, str):
			for t in n.targets:
				if isinstance(t, ast.Name):
					ra[t.id] = n.value.value
	return ra


@ca("v923 một nguồn: mọi lời gọi mo_hinh_ai.goi trong app truyền viec= là mã có tên trên màn; chỉ mo_hinh_ai đặt tiêu đề khoá Anthropic")
def _mot_nguon():
	goc = GOC / "vagabond"
	loi, so_cho, tieu_de = [], 0, []
	for p in sorted(goc.rglob("*.py")):
		if "khung" in p.parts or "patches" in p.parts:
			continue
		s = p.read_text(encoding="utf-8")
		# v1406 zalo_gd_goi gõ cửa lịch chạy của claude.ai bằng mã riêng của lịch, không gọi mô hình: được ghi số bản, vẫn cấm khoá API.
		if ("x-api-key" in s or ("anthropic-version" in s and p.name != "zalo_gd_goi.py")) and p.name != "mo_hinh_ai.py":
			tieu_de.append(p.name)
		if "mo_hinh_ai" not in s:
			continue
		cay = ast.parse(s)
		hang = _ten_hang(cay)
		for n in ast.walk(cay):
			if not (isinstance(n, ast.Call) and isinstance(n.func, ast.Attribute) and n.func.attr == "goi"
					and isinstance(n.func.value, ast.Name) and n.func.value.id == "mo_hinh_ai"):
				continue
			so_cho += 1
			v = [k.value for k in n.keywords if k.arg == "viec"]
			if not v:
				loi.append("%s:%d thiếu viec=" % (p.name, n.lineno))
				continue
			v = v[0]
			if isinstance(v, ast.Constant):
				ma = v.value
			elif isinstance(v, ast.Name) and v.id in hang:
				ma = hang[v.id]
			elif isinstance(v, ast.Name) and v.id == "viec" and p.name == "hop_thu_tro_ly.py":
				continue  # _goi nhận viec từ người gọi; mặc định tra_loi_khach chốt ở ca dưới.
			elif isinstance(v, ast.Name) and v.id == "viec" and p.name == "bai_dang.py":
				continue  # v954: _goi_ai nhận viec từ người gọi; mặc định và người gọi chốt ở dưới.
			elif isinstance(v, ast.Name) and v.id == "viec" and p.name == "bao_tri.py":
				continue  # v1344: ai_doc_anh nhận viec từ người gọi; mọi người gọi chốt ở dưới.
			else:
				loi.append("%s:%d viec không đọc được" % (p.name, n.lineno))
				continue
			if ma not in T.TEN_VIEC or ma == "khac":
				loi.append("%s:%d viec=%r chưa có tên" % (p.name, n.lineno, ma))
	la("không chỗ nào sai mã việc", loi, [])
	# 20/12/2026: tro_ly, bai_dang, tuyen_dung_ai, hop_thu_tro_ly, atelier, atelier_ai, bao_tri, doc_so_cong_thuc.
	dung("đã quét đủ các chỗ gọi (>= 8, được %d)" % so_cho, so_cho >= 8)
	la("chỉ mo_hinh_ai đặt tiêu đề khoá Anthropic", tieu_de, [])
	dung("_goi_ai mặc định soạn bài", 'def _goi_ai(doc, noi, hieu, he=None, viec="soan_bai"' in (goc / "bai_dang.py").read_text(encoding="utf-8"))
	for ten in ("bai_dang.py", "chu_len_hinh.py", "kich_ban_video.py"):
		for n in ast.walk(ast.parse((goc / ten).read_text(encoding="utf-8"))):
			if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "_goi_ai":
				ma = [k.value.value for k in n.keywords if k.arg == "viec"] or (["soan_bai"] if ten == "bai_dang.py" else ["thiếu"])
				dung("%s:%d mã việc có tên" % (ten, n.lineno), ma[0] in T.TEN_VIEC and ma[0] != "khac")
	goi_anh = []
	for p in sorted(goc.glob("*.py")):
		s = p.read_text(encoding="utf-8")
		if "ai_doc_anh" not in s:
			continue
		cay = ast.parse(s)
		hang = _ten_hang(cay)
		for n in ast.walk(cay):
			if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "ai_doc_anh":
				v = n.args[3]
				goi_anh.append(v.value if isinstance(v, ast.Constant) else hang.get(getattr(v, "id", "")))
	la("v1344 mọi nơi gọi ai_doc_anh truyền mã việc có tên", sorted(str(x) for x in goi_anh), ["doc_anh_xe", "doc_tem_may"])
	dung("mã đọc ảnh có tên", all(x in T.TEN_VIEC for x in goi_anh))
	s = (goc / "hop_thu_tro_ly.py").read_text(encoding="utf-8")
	dung("_goi mặc định trả lời khách", 'viec="tra_loi_khach"' in s)
	for ten in ("hop_thu_tro_ly.py", "hop_thu_goi_y.py", "hop_thu_don.py", "tro_ly_bo_de.py"):
		s = (goc / ten).read_text(encoding="utf-8")
		for n in ast.walk(ast.parse(s)):
			if isinstance(n, ast.Call) and getattr(n.func, "attr", getattr(n.func, "id", "")) == "_goi" \
					and ten != "hop_thu_tro_ly.py":
				dung("%s:%d _goi có viec=" % (ten, n.lineno), any(k.arg == "viec" for k in n.keywords))
