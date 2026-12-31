# -*- coding: utf-8 -*-
"""v1331: người đã bấm Huỷ thì nhịp chạy sau không lặng lẽ lập lại (31/12/2026).

Sales huỷ hoá đơn nháp của một đơn đã giao. Huỷ tờ nháp nhả mã đơn ra, nên nhịp
đồng bộ 30 phút sau không thấy tờ đó và lập tờ nháp mới; tờ mới sẽ ghi sổ, xuất
hoá đơn lúc 23:00. Huỷ hai lần, máy lập lại hai lần.

Cùng loại: phiếu thu nháp của đơn đặt trước. Kế toán huỷ thì phiếu vẫn được tính
là tiền đã nhận mà không ghi sổ được nữa, đơn kẹt không giao được.

Chạy ĐÚNG `_upsert_hoa_don` và `ung_truoc_don.khop` thật trên cơ sở dữ liệu giả.
"""

import re
import subprocess
import sys
import unicodedata
from pathlib import Path
from types import SimpleNamespace as NS
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu import thu_codex_531 as c531
from vagabond.khung.kiem_thu import thu_xhd_dong_bo_khong_de_595 as c595

NGAY = "2026-11-20"
MAI = "2026-11-21"


def _khop(r, loc):
	return all((r.get(k) or "") == (v or "") if not isinstance(v, int) else int(r.get(k) or 0) == v for k, v in loc.items())


def _dong_bo(bang, ngay=NGAY, pid="VGB-THU-1"):
	"""Một nhịp `_upsert_hoa_don` thật; `bang` là các tờ hoá đơn đang có."""
	def gv(dt, loc, *a, **k):
		for r in bang:
			if _khop(r, loc):
				return c595.D(r) if k.get("as_dict") else r["name"]
		return None

	def moi(*a):
		d = c595._to(name="HD-%d" % (len(bang) + 1))
		d["insert"] = d["save"] = lambda *x, **y: None if any(r is d for r in bang) else bang.append(d)
		return d
	f = NS(db=NS(get_value=gv, exists=lambda *a, **k: True), new_doc=moi,
		get_doc=lambda dt, ten: [r for r in bang if r["name"] == ten][0], get_all=lambda *a, **k: [],
		log_error=lambda *a, **k: None, throw=lambda m: (_ for _ in ()).throw(Exception(m)))
	g = dict(frappe=f, re=re, unicodedata=unicodedata, flt=lambda x: float(x or 0), cint=lambda x: int(x or 0),
		hoa_don_vat=NS(sach_dia_chi_xhd=lambda s: s, thieu_ten_rieng=lambda t: False, nguoi_mua_cua_don=lambda o: ("", "", "", ""),
			chuan_mst=lambda s: s),
		_dong_hang=lambda *a: ([{"item_code": "BANH", "qty": 1, "rate": 100}], []), _lech_pancake=lambda *a: 0,
		giu_khach_cua_don=lambda *a: True, _giam_tu_diem=lambda *a: 0, _giam_rieng=lambda *a: 0, _doan_thanh_toan=lambda *a: ("", ""),
		_dien_dong_thanh_toan=lambda *a: None, _bu_dong_thanh_toan=lambda *a: None, _dien_the_pancake=lambda *a: None,
		nghi_cong_no=lambda *a: 0, _pt_don_web=lambda *a: ("", ""), _yeu_cau_xhd_dung_don=lambda ma: None)
	c595._nap(g)
	with patch.dict(sys.modules, {"vagabond.khach_hang": NS(la_khach_gop=lambda x: False),
			"vagabond.api": NS(tra_mst=lambda m: {})}):
		return g["_upsert_hoa_don"]({"id": pid, "display_id": pid}, ngay, "CT", "KH")


def _huy(r):
	"""Đúng ba ô chung_tu.danh_dau_huy ghi."""
	r.update(vgb_huy=1, vgb_ma_pancake_huy=r["custom_pancake_id"], custom_pancake_id=None)


@ca("v1331: huỷ hoá đơn nháp rồi đồng bộ hai lượt, KHÔNG có tờ mới; máy báo đã huỷ")
def _():
	bang = []
	la("lượt đầu lập tờ", _dong_bo(bang)[0], "tao_moi")
	la("một tờ mang mã đơn", [(r["custom_pancake_id"], str(r["posting_date"])) for r in bang], [("VGB-THU-1", NGAY)])
	_huy(bang[0])
	la("hai lượt sau", [_dong_bo(bang), _dong_bo(bang)], [("da_huy_si", "HD-1")] * 2)
	la("vẫn một tờ", len(bang), 1)
	la("đơn khác cùng ngày không bị vạ", _dong_bo(bang, pid="VGB-THU-2")[0], "tao_moi")


@ca("v1331: gỡ dấu huỷ thì đồng bộ dùng lại đúng tờ cũ; đơn dời sang ngày khác thì ngày mới lập hoá đơn bình thường")
def _():
	bang = []
	_dong_bo(bang)
	_huy(bang[0])
	la("ngày mới lập tờ", _dong_bo(bang, MAI)[0], "tao_moi")
	la("tờ mới mang ngày mới", [str(r["posting_date"]) for r in bang], [NGAY, MAI])
	bang = [bang[0]]
	bang[0].update(vgb_huy=0, custom_pancake_id="VGB-THU-1", vgb_ma_pancake_huy="")
	la("gỡ huỷ", _dong_bo(bang), ("cap_nhat", "HD-1"))


@ca("v1331 Codex #1399: kế toán đổi ngày hoá đơn rồi mới huỷ thì ngày giao gốc cũng không lập lại; ngày khác hẳn vẫn lập")
def _():
	bang = []
	_dong_bo(bang)
	# Đúng việc ngay_ban.ghi_khi_doi và _doi_ngay_ban_nhap làm.
	bang[0].update(vgb_ngay_ban=NGAY, posting_date="2026-11-19")
	_huy(bang[0])
	la("đồng bộ ngày giao gốc", _dong_bo(bang), ("da_huy_si", "HD-1"))
	la("đồng bộ ngày hoá đơn", _dong_bo(bang, "2026-11-19"), ("da_huy_si", "HD-1"))
	la("vẫn một tờ", len(bang), 1)
	la("đơn dời ngày hẳn", _dong_bo(bang, MAI)[0], "tao_moi")


@ca("v1331 Codex #1399: phiếu thu đã ghi sổ rồi bị huỷ, nhịp khớp cũng KHÔNG lập lại; khoản mới của đơn vẫn nhận")
def _():
	may = _may_da_coc()
	with c531._gan(c531._vao(may)):
		_chay(may, c531._hoi_tkr)
		may.pe[0].update(docstatus=2)
		la("về chờ cọc", [_chay(may, c531._hoi_tkr)["trang_thai"], _chay(may, c531._hoi_tkr)["trang_thai"]], ["cho_coc"] * 2)
		la("không lập phiếu mới", len(may.pe), 1)
		may.bt.append(c531._bt("BT-8", 7560000, "TKR26110001 tra du"))
		_chay(may, c531._hoi_tkr)
		la("khoản mới vẫn lập phiếu", [p["vgb_gd_tkr"] for p in may.pe], ["BT-7", "BT-8"])


@ca("v1331: dọn tờ trùng (một tờ huỷ, một tờ sống) thì đồng bộ vẫn cập nhật tờ sống; đơn thiếu mã không vướng tờ huỷ không mã")
def _():
	bang = []
	_dong_bo(bang)
	_huy(bang[0])
	bang.append(c595._to(name="HD-2", custom_pancake_id="VGB-THU-1", vgb_huy=0, posting_date=NGAY))
	la("tờ sống", _dong_bo(bang), ("cap_nhat", "HD-2"))
	g = c595._nap(dict(re=re, unicodedata=unicodedata, frappe=NS(db=NS(get_value=lambda *a, **k: "HD-LA"))))
	la("mã rỗng", g["to_nhap_da_huy_cua_don"]("", NGAY), None)


def _may_da_coc():
	return c531._MayChu(so=[c531.SO_TKR], bt=[c531._bt("BT-7", 3780000, "TKR26110001 coc")])


def _chay(may, ham):
	kn = may.chay("K", ham)
	may.cho_toi(lambda: kn.xong, "chạy xong")
	c531._khong_loi(may, kn)
	return kn.kq


@ca("v1331: kế toán huỷ phiếu thu nháp của đơn đặt trước: không còn tính là tiền đã nhận, nhịp khớp KHÔNG lập lại; gỡ dấu huỷ thì tính lại; khoản khác vẫn nhận")
def _():
	from vagabond import doi_soat_sepay as dss

	may = _may_da_coc()
	with c531._gan(c531._vao(may)):
		_chay(may, c531._hoi_tkr)
		la("đã cọc", (len(may.pe), may.doc_lai(c531._hoi_tkr)["trang_thai"]), (1, "da_coc"))
		may.pe[0]["vgb_huy"] = 1
		la("huỷ rồi thì chờ cọc", [_chay(may, c531._hoi_tkr)["trang_thai"], _chay(may, c531._hoi_tkr)["trang_thai"]], ["cho_coc"] * 2)
		la("không lập phiếu mới", len(may.pe), 1)
		la("dòng sao kê nhả ra cho nơi khác", _chay(may, lambda: dss.chu_cua_giao_dich(["BT-7"])), {})
		# Khách chuyển lại CẢ đơn: chỉ nhận được khi phiếu huỷ không còn cộng vào số đã thu.
		may.bt.append(c531._bt("BT-8", 7560000, "TKR26110001 tra du"))
		_chay(may, c531._hoi_tkr)
		la("khoản mới vẫn lập phiếu", [p["vgb_gd_tkr"] for p in may.pe], ["BT-7", "BT-8"])
		may.pe[0]["vgb_huy"] = 0
		la("gỡ dấu huỷ thì tính lại", may.doc_lai(c531._hoi_tkr)["trang_thai"], "du_tien")


@ca("v1331: phiếu nháp thừa đã huỷ không chặn ghi sổ phiếu đúng cùng dòng sao kê")
def _():
	from vagabond import ung_truoc_don as utd

	may = _may_da_coc()
	with c531._gan(c531._vao(may)):
		_chay(may, c531._hoi_tkr)
		may.pe.append(dict(may.pe[0], name="PE-THUA"))
		la("hai phiếu cùng giữ", len(_chay(may, lambda: utd.phieu_chiem(["BT-7"]))), 2)
		may.pe[1]["vgb_huy"] = 1
		la("còn phiếu đúng", [p["name"] for p in _chay(may, lambda: utd.phieu_chiem(["BT-7"]))], ["PE-1"])
		dung("dòng đã gỡ chỉ tính cho đúng đơn", _chay(may, lambda: utd.dong_da_go("SO-1", ["BT-7"])) and not _chay(may, lambda: utd.dong_da_go("SO-2", ["BT-7"])))


@ca("v1331 màn Chi tiết đơn: kế toán thấy và bấm được Gỡ dấu huỷ, Sales không thấy; hộp Huỷ đơn nói rõ máy không lập lại")
def _():
	r = subprocess.run(["node", str(Path(__file__).parent / "hanh_vi" / "go_huy_don_1331.js")], capture_output=True, text=True, timeout=60)
	dung("ca màn hình: " + (r.stderr or "")[-600:], r.returncode == 0 and "ĐẠT" in r.stdout)
