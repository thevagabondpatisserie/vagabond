# -*- coding: utf-8 -*-
"""v931: chép hướng dẫn chế biến từ món khác (anh Việt 21/12/2026 chọn "Chép từ
món khác"). Bẫy giữ:
  1. dị ứng (lẫn vết, ăn kiêng) bị chép từ món khác sang: nhãn sai trên tem, web;
  2. dòng bảng con mang name, parent của món nguồn: lưu đè dòng của món nguồn;
  3. thêm ô mới vào bảng con mà quên quyết có chép hay không;
  4. chép là lưu luôn, Bếp chưa kịp soát.
Dữ liệu giả.
"""

import io
import json
import os
import subprocess
import tempfile

from vagabond.khung.kiem_thu.nen import ca, dung, gia_lap, la

gia_lap()
from vagabond import an_toan_mon as A  # noqa: E402
from vagabond import huong_dan_che_bien as H  # noqa: E402

GOC = os.path.dirname(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

HD = {
	"name": "HDCB-A", "ma_mon": "TP1", "me_chuan": 1000, "anh_dat_chinh": "/files/a.jpg",
	"tg_chuan_bi": 10, "tg_lam": 40, "tg_nghi": 0, "dung_cu": "Lò",
	"dinh_luong": [{"name": "dl1", "ten": "Bột mì Mẫu", "so_luong": 100}],
	"buoc": [{"name": "b1", "parent": "HDCB-A", "idx": 1, "cong_doan": "Nhào", "mo_ta": "Nhào 10 phút",
		"diem_toi_han": "CCP", "bieu_mau": "Sổ nhiệt", "anh": "/files/b1.jpg"}],
	"tieu_chi": [{"name": "q1", "parent": "HDCB-A", "tieu_chi": "Màu vỏ", "dat_khi": "vàng đều",
		"loai_do": "brix", "do_tu": 60, "do_den": 65, "xu_ly": "Làm lại", "anh_dat": "/files/q.jpg"}],
}
TT = {"moc": "ra_lo", "chang": {"chinh": 48, "trung_bay": 4}, "bao_quan": "mat", "dung": ["hop_nap"],
	"khach": [], "vet": ["sua", "trung"], "an_kieng": ["chay"],
	"khac": {"bao_quan": "Tủ 10°C", "vet": "Hạt thông", "an_kieng": "Có cồn"}}


@ca("v931 chép: chỉ phần được chọn; dị ứng, lẫn vết, ăn kiêng KHÔNG chép; dòng mới không mang name của món nguồn")
def _ban_chep():
	r = H.ban_chep(HD, TT, ["buoc", "an_toan", "tieu_chi"])
	la("bước chép đủ chữ", (r["buoc"][0]["cong_doan"], r["buoc"][0]["diem_toi_han"], r["buoc"][0]["bieu_mau"]), ("Nhào", "CCP", "Sổ nhiệt"))
	dung("dòng bước không mang name, parent, idx", not ({"name", "parent", "idx"} & set(r["buoc"][0])))
	dung("ảnh bước của món nguồn không chép", "anh" not in r["buoc"][0])
	la("thời gian, dụng cụ đi theo phần bước", (r["tg_lam"], r["dung_cu"]), (40, "Lò"))
	la("tiêu chí QC chép số đo", (r["tieu_chi"][0]["loai_do"], r["tieu_chi"][0]["do_tu"], r["tieu_chi"][0]["do_den"]), ("brix", 60, 65))
	dung("tiêu chí không mang name, không ảnh", not ({"name", "parent", "anh_dat"} & set(r["tieu_chi"][0])))
	at = r["an_toan"]
	la("hạn dùng, bảo quản chép", (at["moc"], at["chang"]["chinh"], at["bao_quan"], at["khac"]["bao_quan"]), ("ra_lo", 48, "mat", "Tủ 10°C"))
	dung("không chép lẫn vết, ăn kiêng", "vet" not in at and "an_kieng" not in at)
	dung("không chép chữ Khác của lẫn vết, ăn kiêng", "vet" not in at["khac"] and "an_kieng" not in at["khac"])
	for k in ("dinh_luong", "me_chuan", "anh_dat_chinh", "ma_mon", "name", "trang_thai"):
		dung("không chép " + k, k not in r)
	at["chang"]["chinh"] = 1
	at["dung"].append("x")
	la("bản chép không dính tham chiếu với món nguồn", (TT["chang"]["chinh"], TT["dung"]), (48, ["hop_nap"]))
	r = H.ban_chep(HD, TT, ["tieu_chi", "la"])
	la("chỉ phần chọn; khoá lạ bỏ", sorted(r), ["tieu_chi"])
	try:
		H.ban_chep(HD, TT, ["la"])
		dung("không chọn phần nào hợp lệ thì báo", False)
	except ValueError as e:
		dung("không chọn phần nào hợp lệ thì báo", "Chưa chọn" in str(e))
	la("bản chép qua được cửa ghi an toàn", A.chuan_hoa(H.ban_chep(HD, TT, ["an_toan"])["an_toan"])["bao_quan"], "mat")


def _o_bang(ten):
	p = os.path.join(GOC, "vagabond", "doctype", ten, ten + ".json")
	d = json.load(io.open(p, encoding="utf-8"))
	return {f["fieldname"] for f in d["fields"] if f.get("fieldtype") not in ("Section Break", "Column Break", "Tab Break")}


@ca("v931 chép: mọi ô của bảng Bước, Tiêu chí QC đã quyết chép hay không (thêm ô mới là phải chọn)")
def _phu_o():
	la("bảng Bước", _o_bang("vagabond_hdcb_buoc"), set(H.O_BUOC) | set(H.O_BUOC_BO))
	la("bảng Tiêu chí QC", _o_bang("vagabond_hdcb_qc"), set(H.O_TIEU_CHI) | set(H.O_TIEU_CHI_BO))
	la("ba phần chép", [k for k, _t, _g in H.PHAN_CHEP], ["buoc", "an_toan", "tieu_chi"])
	# Ô màn xét "sẽ thay" (o_cua_phan) phải đúng là các ô ban_chep trả về: một nguồn.
	for k, _t, _g in H.PHAN_CHEP:
		la("phần %s: ô sẽ thay = ô chép" % k, sorted(H.o_cua_phan(k)), sorted(H.ban_chep(HD, TT, [k])))


@ca("v931 chép: bấm thật trên màn (hộp chọn có ảnh, tìm, bỏ tích, hỏi lại, Huỷ, chép, không tự lưu), bản lưu qua cửa ghi")
def _hanh_vi():
	tep = []
	for du in (A.danh_muc(), H.phan_cho_man()):
		with tempfile.NamedTemporaryFile("w", suffix=".json", delete=False, encoding="utf-8") as f:
			json.dump(du, f, ensure_ascii=False)
			tep.append(f.name)
	try:
		goi = os.path.join(os.path.dirname(os.path.abspath(__file__)), "hanh_vi", "chep_huong_dan_931.js")
		r = subprocess.run(["node", goi] + tep, capture_output=True, timeout=60)
	finally:
		for t in tep:
			os.unlink(t)
	ra = r.stdout.decode("utf-8").strip().splitlines()
	la("node chạy được: " + r.stderr.decode("utf-8")[-400:], r.returncode, 0)
	dung("node báo đạt", any(d.startswith("PASS") for d in ra))
	gui = json.loads(ra[-1])
	tt = A.chuan_hoa(gui["an_toan"])
	la("lưu sau khi chép: hạn dùng của món nguồn, lẫn vết của món này", (tt["moc"], tt["chang"]["chinh"], tt["vet"], tt["an_kieng"]),
		("ra_lo", 48, ["sua"], ["chay"]))
