# -*- coding: utf-8 -*-
"""v830: nút Gỡ hoá đơn đã nối trên màn phiếu chi (chị Dung 15/12/2026).

Kế toán nối nhầm một hoá đơn vào phiếu chi (cấn trên app) và không có đường
gỡ: màn phiếu chỉ ghi "Không có thao tác cho vai trò của bạn". Ca kiểm chạy
hàm thật của máy chủ với Frappe giả và màn thật trên DOM giả. Dữ liệu giả.
"""

import json
import subprocess
import unittest.mock
from pathlib import Path

from vagabond.khung.kiem_thu.nen import ca, dung, la, nem

GOC = Path(__file__).resolve().parents[3]


def _lan(hd, ok=1):
	return {"payload": {"ncc": "NCC-GIA", "hoa_don": {hd: "150000"}}, "ket_qua": {"ok": ok}}


def _ref(dt, ten, tien):
	return {"reference_doctype": dt, "reference_name": ten, "allocated_amount": tien}


@ca("v830 gỡ được: chỉ tờ do lần cấn trên app nối vào và còn trên phiếu")
def _go_duoc():
	from vagabond import coc_app as c

	lich = {"CC-1": _lan("PI-A"), "CC-2": _lan("PI-B", ok=0), "go:CC-3": {"payload": {"hoa_don": "PI-C", "ly_do": "noi nham"}, "ket_qua": {"ok": 1, "hoa_don": "PI-C"}},
		"CC-4": _lan("PI-D")}
	refs = [
		_ref("Purchase Invoice", "PI-A", 100000), _ref("Purchase Invoice", "PI-A", 50000),
		_ref("Purchase Invoice", "PI-B", 70000),   # lần cấn bị từ chối
		_ref("Purchase Invoice", "PI-C", 90000),   # chỉ có trong lần gỡ
		_ref("Purchase Invoice", "PI-GOC", 80000),  # phân bổ gốc của phiếu
		_ref("Purchase Order", "PO-A", 30000),
	]
	la("chỉ PI-A, cộng đủ hai dòng", c.hoa_don_go_duoc(lich, refs), [{"hoa_don": "PI-A", "tien": 150000.0}])
	la("đã gỡ rồi (không còn trên phiếu) thì không còn", c.hoa_don_go_duoc({"CC-4": _lan("PI-D")}, refs), [])
	la("lịch sử rỗng", c.hoa_don_go_duoc({}, refs), [])
	la("lịch sử hỏng", c.hoa_don_go_duoc(None, refs), [])


@ca("v830 lý do gỡ bắt buộc, gọn khoảng trắng")
def _ly_do():
	from vagabond import coc_app as c

	dung("trống bị chặn", not c.kiem_ly_do_go("  ")[0])
	dung("dưới 5 ký tự bị chặn", not c.kiem_ly_do_go("abc")[0])
	la("đủ thì gọn khoảng trắng", c.kiem_ly_do_go("  nối   nhầm  ")[:2], (True, "nối nhầm"))


class _Dong(dict):
	def as_dict(self):
		return dict(self)


class _PE(object):
	def __init__(self, lich, refs, docstatus=1):
		self.name, self.docstatus = "APP-GIA-1", docstatus
		self.payment_type, self.party_type = "Pay", "Supplier"
		self.references = [_Dong(r) for r in refs]
		self._lich = json.dumps(lich)
		self.binh_luan = []

	def get(self, k):
		return self._lich if k == "vgb_lan_can_coc" else None

	def check_permission(self, *_a):
		return True

	def add_comment(self, *a):
		self.binh_luan.append(a)


def _chay(pe, **kw):
	from vagabond import coc_app as c

	go, ghi = [], []
	tham_so = dict(payment_entry=pe.name, hoa_don="PI-A", ly_do="nối nhầm phiếu", ma_lan="CC-ma-lan-gia-01")
	tham_so.update(kw)

	def set_value(dt, ten, truong, gia_tri, **_k):
		ghi.append(gia_tri)
		pe._lich = gia_tri

	with unittest.mock.patch.object(c.hs, "_kiem", lambda *a: None), \
			unittest.mock.patch.object(c.frappe, "get_doc", lambda *a, **k: pe), \
			unittest.mock.patch.object(c.frappe.db, "get_value", lambda *a, **k: None), \
			unittest.mock.patch.object(c.frappe.db, "set_value", set_value), \
			unittest.mock.patch("vagabond.tra_truoc_ncc.go_phan_bo", lambda p, h: go.append((p, h)) or "UNREC-GIA-1"):
		kq = c.go_hoa_don_da_noi(**tham_so)
	return kq, go, ghi


@ca("v830 gỡ đúng tờ, ghi lịch sử, bấm lại cùng mã lần không gỡ hai lần")
def _go_va_bam_lai():
	pe = _PE({"CC-1": _lan("PI-A")}, [_ref("Purchase Invoice", "PI-A", 150000)])
	kq, go, ghi = _chay(pe)
	la("gỡ đúng phiếu, đúng tờ", go, [("APP-GIA-1", "PI-A")])
	la("kết quả", (kq["ok"], kq["hoa_don"], kq["tien"], kq["go_phan_bo"]), (1, "PI-A", 150000.0, "UNREC-GIA-1"))
	dung("ghi lần gỡ vào lịch sử", "go:CC-ma-lan-gia-01" in json.loads(ghi[-1]))
	dung("ghi lý do vào lịch sử phiếu", "nối nhầm phiếu" in pe.binh_luan[0][1])
	kq2, go2, _ = _chay(pe)
	la("bấm lại trả kết quả cũ", (kq2.get("da_lam_roi"), kq2["go_phan_bo"]), (1, "UNREC-GIA-1"))
	la("không gỡ lần hai", go2, [])
	nem("cùng mã lần mà khác tờ thì chặn", lambda: _chay(pe, hoa_don="PI-KHAC"))


@ca("v830 chặn: tờ không do lần cấn nối, phiếu chưa ghi sổ, thiếu lý do")
def _chan():
	refs = [_ref("Purchase Invoice", "PI-A", 150000), _ref("Purchase Invoice", "PI-GOC", 80000)]
	pe = _PE({"CC-1": _lan("PI-A")}, refs)
	nem("tờ gốc của phiếu không gỡ ở đây", lambda: _chay(pe, hoa_don="PI-GOC"))
	nem("thiếu lý do", lambda: _chay(pe, ly_do="  "))
	nem("phiếu chưa ghi sổ", lambda: _chay(_PE({"CC-1": _lan("PI-A")}, refs, docstatus=0)))
	nem("mã lần sai dạng", lambda: _chay(pe, ma_lan="x"))


@ca("v830 màn thật: nút Gỡ hoá đơn đã nối (hanh_vi/go_hoa_don_830.js)")
def _man():
	r = subprocess.run(["node", "vagabond/khung/kiem_thu/hanh_vi/go_hoa_don_830.js"], cwd=GOC,
		capture_output=True, text=True, timeout=120)
	la(r.stdout[-1500:] + r.stderr[-1500:], r.returncode, 0)
	dung("đủ 6 ca", "6 ca dat, 0 ca hong" in r.stdout)


@ca("v830 màn phiếu chi gọi go_duoc chỉ khi phiếu có lần cấn và người xem là kế toán")
def _dieu_kien_man():
	s = (GOC / "vagabond" / "public" / "js" / "bep" / "04-tao-phieu.js").read_text(encoding="utf-8")
	i = s.index("var goDs = null;")
	than = s[i:i + 600]
	dung("điều kiện đủ", "d.docstatus === 1 && d.party_type === 'Supplier' && d.vgb_lan_can_coc && hsCoQuyenCanCoc()" in than)
	dung("nối nút sau khi vẽ", "if (goDs && goDs.length) pvNoiGoHd(goDs, name);" in s)
