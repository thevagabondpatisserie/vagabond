# -*- coding: utf-8 -*-
"""v1184 món máy tính cho bếp nằm sẵn ở màn Lập phiếu điều chuyển (anh Việt duyệt 29/12/2026).
Phép điền số, cửa đọc, và thao tác trên màn. Ghi sổ thật: kiem_that/thu_mon_may_tinh_1184.py."""
import json
import os
import subprocess
import types
from unittest.mock import patch

from vagabond import chuyen_nhanh as cn
from vagabond import kho_san_xuat as ksx
from vagabond import nguyen_lieu_ke_hoach as nlk
from vagabond import phieu_xin, tu_chuyen_nvl, xuat_kho
from vagabond.khung.kiem_thu.nen import ca, la

TONG, BEP = ksx.KHO_GOC, "Bếp 1 - GIA"


def _d(phieu, ma, con, may=1, can="2026-12-29"):
	return {"phieu": phieu, "ma": ma, "ten_mon": "Tên " + ma, "dvt": "Gram", "con": con, "xin": con, "he_so": 1, "may": may,
		"kho_nhan": BEP, "can_ngay": can, "lap": "2026-12-29"}


def _soan(cho, ton, goi, ham):
	"""cho: mọi dòng đang chờ của kho; ton: tồn kho xuất; goi: quy cách khai trên món."""
	def dong_con(phieu=None, kho_xuat=None, kho_nhan=None, cac_ma=None, tu_ngay=None, **k):
		return [d for d in cho if (not phieu or d["phieu"] == phieu) and (cac_ma is None or d["ma"] in cac_ma)
			and (not kho_nhan or d["kho_nhan"] == kho_nhan)]

	def get_all(dt, filters=None, **k):
		return [types.SimpleNamespace(item_code=m, actual_qty=v) for m, v in ton.items() if m in filters["item_code"][1]]
	with patch.object(xuat_kho.frappe, "get_all", get_all, create=True), patch.object(phieu_xin, "dong_con", dong_con), \
			patch.object(phieu_xin, "moc_thuong", lambda ma: {}), patch.object(tu_chuyen_nvl, "_quy_cach_cua", lambda ma: {m: goi.get(m, 0) for m in ma}), \
			patch.object(cn, "_quyen", lambda: None), patch.object(cn, "_mon", lambda ma: {"BOT": {"image": "/files/gia.jpg"}}):
		return ham()


@ca("v1184 số điền sẵn: phiếu máy từ Kho tổng thì tròn chai, bao; kho lẻ, món chưa khai quy cách, phiếu người lập thì giữ đúng số")
def _so():
	cho = [_d("M1", "BOT", 690), _d("M1", "RUOU", 23), _d("M1", "MUOI", 5)]
	ton, goi = {"BOT": 5000, "RUOU": 1450, "MUOI": 90}, {"BOT": 1000, "RUOU": 700}

	def so(kho, may):
		return {x["ma"]: (x["sl"], x.get("sl_dien")) for x in _soan(cho, ton, goi, lambda: xuat_kho.dong_soan(cho, kho, may=may))}
	# Rượu 1450 = 2 chai + 50 lẻ, đủ cho 23: giao hết phần lẻ trước, không mở chai mới.
	la("Kho tổng, phiếu máy", so(TONG, 1), {"BOT": (690, 1000), "RUOU": (23, 50), "MUOI": (5, None)})
	la("Kho tổng, phiếu người lập", so(TONG, 0), {"BOT": (690, None), "RUOU": (23, None), "MUOI": (5, None)})
	la("kho khác", so("Lab - GIA", 1), {"BOT": (690, None), "RUOU": (23, None), "MUOI": (5, None)})


@ca("v1184 tồn không đủ cho hai bếp: bếp cần sớm lấy trước, số điền tròn bao theo phần được chia")
def _chia():
	cho = [_d("M1", "BOT", 1500, can="2026-12-30"), dict(_d("M2", "BOT", 1500, can="2026-12-29"), kho_nhan="Bếp 2 - GIA")]
	x = _soan(cho, {"BOT": 2000}, {"BOT": 1000}, lambda: xuat_kho.dong_soan(cho[:1], TONG, may=1))[0]
	la("còn 1500, chia được 500, điền một bao", (x["sl"], x["nen_giao"], x["sl_dien"], x["cho_khac"]), (1500, 500, 1000, 1))


@ca("v1184 cửa đọc: chỉ món của phiếu máy cho đúng bếp; món hết để riêng; gộp hai phiếu; chưa đủ hai kho thì rỗng")
def _cua():
	cho = [_d("M1", "BOT", 400), _d("M2", "BOT", 290), _d("M1", "VANI", 5), _d("N1", "SUA", 9, may=0), dict(_d("M3", "KEM", 9), kho_nhan="Bếp 2 - GIA")]
	kq = _soan(cho, {"BOT": 5000, "SUA": 99, "KEM": 99}, {"BOT": 1000}, lambda: cn.mon_may_tinh(TONG, BEP))
	la("món có hàng", [(d["ma"], d["sl"], d["sl_dien"], d["ton"], d["anh"]) for d in kq["dong"]], [("BOT", 690, 1000, 5000, "/files/gia.jpg")])
	la("món hết", kq["het"], ["Tên VANI"])
	for a in ((TONG, None), (None, BEP), (TONG, TONG)):
		la("chưa đủ hai kho %s" % (a,), _soan(cho, {}, {}, lambda: cn.mon_may_tinh(*a)), {"dong": [], "het": []})


_KQ = {}


def _node():
	if not _KQ:
		r = subprocess.run(["node", os.path.join(os.path.dirname(__file__), "hanh_vi", "mon_may_tinh_1184.js")], capture_output=True)
		la("node chạy được: " + r.stderr.decode("utf-8")[:300], r.returncode, 0)
		_KQ.update(json.loads(r.stdout.decode("utf-8")))
	return _KQ


@ca("v1184 màn: chọn xong hai kho là món nằm sẵn với số tròn bao, nói rõ món hết; sửa số, bỏ món rồi ghi sổ không phải chọn phiếu nào")
def _man():
	k = _node()
	la("điền sẵn, không quá tồn", k["san"], [["BOT", 1000], ["RUOU", 200]])
	la("thiếu câu nào trên màn", k["chu"], [])
	la("phiếu máy không lặp ở chip, phiếu người lập vẫn có", k["the"], [False, True])
	la("chỉ mở màn thì không thành bản đang soạn dở", k["nhap"], False)
	la("gửi đúng món Kho giữ, không kèm số phiếu", k["gui"], ["Kho tổng - GIA", "Bếp 1 - GIA", "", [{"ma": "BOT", "sl": 999}]])
	la("phiếu kế tiếp", k["ke_tiep"], [["RUOU", 200]])
	la("mở từ nút Soạn hàng", k["soan"], [["BOT", 1000]])


@ca("v1184 CỔNG CHẶN: đổi bếp thì món bếp cũ không theo sang; đã bỏ thì không tự điền lại; trả lời muộn không rơi vào giỏ màn khác")
def _chan():
	k = _node()
	la("đổi bếp, giữ món tự thêm, không tự điền đè", k["doi_bep"], [["TAY", 3]])
	la("bấm nút thì điền thêm món bếp mới", k["lay"], [["TAY", 3], ["SUA", 40]])
	la("đổi bếp khi chưa thêm gì", k["doi_bep_trong"], [["SUA", 40]])
	la("bỏ hết, phiếu sau vẫn không tự điền, bấm lại thì có", (k["bo"], k["bo_phieu_sau"], k["lay_lai"]), ([], [], 2))
	la("bỏ từng món rồi quay lại màn", k["quay_lai"], [])
	la("trả lời muộn", k["muon"], [[], False])
	la("mất mạng: vẫn lập tay được, phiếu máy hiện lại ở chip", k["hong"], [[], True, True])
	la("mở lại bản soạn dở: số chưa sửa theo số mới, số đã sửa giữ nguyên, món đã giao rồi thì rời giỏ", k["lam_moi"],
		[["BOT", 200, 1], ["SUA", 7, 1], ["GO", 6, 0], ["TAY", 3, 0]])
	la("đã sửa số thì giữ qua ba lần mở lại, kể cả khi số máy trùng đúng số đã sửa", k["sua_giu"], [700, 700, 700])


@ca("v1184 CỔNG CHẶN: dọn phần giao dở đi hết mọi phiếu còn chờ dù tích hơn 100; phiếu người lập, phiếu hôm nay, chưa đụng, đang soạn nháp thì chừa")
def _don_do():
	def p(ten, may=1, tt="Partially Ordered", lap="2026-08-14"):
		return {"phieu": ten, "ma": "BOT", "con": 5, "may": may, "tt": tt, "lap": lap}
	cu = ["M%03d" % i for i in range(130)]
	cho = [p(m) for m in cu] + [p("TRA", tt="Transferred"), p("NGUOI", may=0), p("NAY", lap="2026-08-15"), p("CHUA", tt="Pending"), p("NHAP")]
	ghi = []
	db = types.SimpleNamespace(savepoint=lambda t: None, rollback=lambda **k: None, sql=lambda cau, gt=None, **k: [(1,)] if gt == ("NHAP",) else [])

	def dong_con(phieu=None, kho_xuat=None, khoa=False, **k):
		return [d for d in cho if d["phieu"] == phieu] if phieu else list(cho)
	with patch.object(nlk.frappe, "db", db, create=True), patch.object(nlk, "nowdate", lambda: "2026-08-15"), \
			patch.object(phieu_xin, "dong_con", dong_con), \
			patch.object(phieu_xin, "_ghi_bo", lambda m, chon, ly_do, dong_phieu=True: ghi.append((m, chon[0][1], dong_phieu))):
		ra = nlk._bo_phan_do(TONG)
	la("đủ mọi phiếu, gồm phiếu nhận thiếu trả lại", ra, cu + ["TRA"])
	la("ghi đúng phần còn chờ, không đóng cứng phiếu", ghi, [(m, 5, False) for m in cu + ["TRA"]])
