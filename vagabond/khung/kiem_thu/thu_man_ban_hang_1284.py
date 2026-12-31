"""Trang quét QR trên bàn và màn Tính tiền dạng ô ảnh (anh Việt 31/12/2026). Dữ liệu giả."""

import re
import subprocess
import unittest.mock as um
from pathlib import Path

from vagabond import diem_ban, kiem_kho
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]


@ca("O2O mục Được gọi nhiều: xếp theo số đã bán, chỉ món đang bán ở quầy, không lộ số bán, có trần")
def _xep():
	x = kiem_kho.xep_goi_nhieu
	la("nhiều trước, bằng nhau theo mã; món nghỉ bán, số 0, số âm bị bỏ", x({"A": 2, "B": 9, "C": 2, "NGHI": 50, "Z": 0, "T": -3}, ["C", "A", "B", "Z", "T"]), ["B", "A", "C"])
	la("rỗng", [x({}, ["A"]), x(None, None), x({"A": 1}, [])], [[], [], []])
	nhieu = {"M%02d" % i: i + 1 for i in range(40)}
	la("trần", [len(x(nhieu, nhieu)), x(nhieu, nhieu)[0]], [kiem_kho.GOI_NHIEU_TOI_DA, "M39"])


@ca("O2O số đã bán đọc một lần rồi nhớ 6 giờ, mỗi điểm một khoá; quầy chưa bán gì cũng nhớ")
def _nho():
	kho, dem = {}, []

	class C:
		def get_value(self, k, expires=False):
			return kho.get(k)

		def set_value(self, k, v, expires_in_sec=None):
			kho[k] = v
			dem.append(expires_in_sec)

	ban = {"Q1": {"A": 3.0}, "Q2": {}}
	goi = []
	with um.patch.object(kiem_kho.frappe, "cache", lambda: C(), create=True), \
			um.patch.object(diem_ban, "da_ban_gan_day", lambda q: goi.append(q) or ban[q]):
		r = [kiem_kho._da_ban_cua_quay({"ma": m, "quay": q}) for m, q in (("D1", "Q1"), ("D1", "Q1"), ("D2", "Q2"), ("D2", "Q2"))]
	la("đúng quầy", r, [{"A": 3.0}, {"A": 3.0}, {}, {}])
	la("mỗi quầy đọc một lần, giữ 6 giờ", [goi, dem], [["Q1", "Q2"], [21600, 21600]])


@ca("Một nguồn số đã bán của quầy: Bảng giá điểm và trang QR cùng gọi da_ban_gan_day")
def _mot_nguon():
	s = (GOC / "vagabond/diem_ban.py").read_text() + (GOC / "vagabond/kiem_kho.py").read_text()
	la("chỉ một câu cộng số đã bán theo quầy", len(re.findall(r"si\.vgb_quay = %s and si\.posting_date >= %s", s)), 1)


@ca("Màn Tính tiền hai cột (node, mã nguồn thật): gom ô Đá, Nóng, chạm vào giỏ, đủ khúc")
def _pos():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/pos_o_anh_1284.js"], cwd=GOC, capture_output=True, text=True, timeout=60)
	la(r.stdout[-2000:] + r.stderr[-1000:], r.returncode, 0)
	dung("đủ 5 ca", "5 ca dat, 0 ca hong" in r.stdout)
