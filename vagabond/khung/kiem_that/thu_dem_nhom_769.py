"""v769 (su co 10/12/2026): Frappe v16 chan ham SQL dang chuoi trong fields cua get_all
("count(name) as so"), nut Gui mon bao "Chua tai duoc mon". Ca nay chay that tren MariaDB:
dem_nhom.dem_theo dung cu phap dict ma Frappe that chap nhan, dem dung theo nhom; mon_de_gui
va ds_tin goi duoc tren Frappe that khong loi.

Du lieu: ToDo gia co mo ta rieng cua ca, nam trong diem luu cua nen.py nen bien mat sau ca.
mon_de_gui va ds_tin goi voi chu tim rieng cua ca, khong khop ban ghi that nao; nguon the web
(Merchant, dot Dac biet, don web) va ham do ho so khach thay bang ham gia (Codex #709, loai 15).
"""

import frappe

from vagabond import dem_nhom
from vagabond.khung.kiem_that.nen import ca, la, dung


@ca("v769 site: dem theo nhom bang cu phap dict chay tren Frappe that, mon_de_gui va ds_tin khong loi")
def _():
	nhan = "KT769-" + frappe.generate_hash(length=8)
	for tt in ("Open", "Open", "Closed"):
		frappe.get_doc({"doctype": "ToDo", "description": nhan, "status": tt}).insert(ignore_permissions=True)
	ra = dem_nhom.dem_theo("ToDo", "status", {"description": nhan})
	la("dem dung theo nhom", ra, {"Open": 2, "Closed": 1})
	la("or_filters van dem duoc", dem_nhom.dem_theo("ToDo", "status", {"description": nhan},
		[["status", "=", "Closed"]]), {"Closed": 1})
	import unittest.mock as um

	from vagabond import hop_thu_don

	# Codex #709: nguon bo sung the web (Merchant, dot Dac biet, don web) la du lieu that, thay bang
	# ham gia ghi lai dau vao; truy van dem va tim mon van chay that tren Frappe, loc theo chu cua ca.
	vao = []
	with um.patch.object(hop_thu_don, "_the_tu_item", lambda rows: vao.append(list(rows)) or []), \
			um.patch.object(hop_thu_don, "_web_theo_ma", lambda *a, **k: (_ for _ in ()).throw(AssertionError("doc web that"))):
		kq = hop_thu_don.mon_de_gui(tim=nhan)
	la("mon_de_gui chi dua cho the cac dong cua ca (rong)", vao, [[]])
	la("mon_de_gui voi chu tim cua ca: khong mon nao", (kq["ds"], kq["tong"]), ([], 0))
	dung("mon_de_gui tra du khoa", set(kq) >= {"ds", "nhom", "tong", "tran"})
	from vagabond import zalo_kich_ban

	# Tim khach theo chu cua ca: thay ham do ho so khach that bang ham gia, khong doc Customer that.
	with um.patch.object(zalo_kich_ban, "_khach_khop", lambda tim: []):
		kq = zalo_kich_ban.ds_tin(sorted(zalo_kich_ban.MA_KB)[0], "", 0, nhan)
	la("ds_tin voi chu tim cua ca: khong dong nao, dem 0", (kq["ds"], kq.get("dem", {}).get("tat_ca")), ([], 0))
