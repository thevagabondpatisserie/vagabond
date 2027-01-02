"""v914 (anh Việt chọn 19/12/2026): gộp 4 cặp ô của phân hệ Bán hàng.

Kiểm Kiểm bánh theo mùa, Thu tiền đơn web, Bảng giá sỉ và In QR tại bàn thôi là
ô riêng trên phân hệ, thành thẻ thứ hai ở đầu màn bạn của nó (VGB_CAP):
  1. bảng nhóm Bán hàng không còn bốn ô đó, ô bạn vẫn còn, tổng 22 ô;
  2. thanh hai thẻ chạy THẬT bằng node: đủ hai thẻ khi có quyền màn kia, rỗng khi
     không có, thẻ đang đứng không bấm được, chữ đủ 44 điểm;
  3. ô đã gộp vẫn có trong danh bạ tìm và ghim, ghi phân hệ của ô bạn;
  4. mọi màn của cặp đều đặt thanh ở đầu thân màn.

Toàn phép thuần, không Frappe, không requests.
"""

import io
import json
import os
import subprocess

from vagabond.khung.kiem_thu import thu_gom_nhom_565
from vagabond.khung.kiem_thu.nen import ca, dung, la

BEP = os.path.join(os.path.dirname(thu_gom_nhom_565.JS))
GOP = ["KBM", "TDW", "BGSI", "GMBQR"]
BAN = ["KBD", "DGQ", "BSIKH", "BTM"]


def _doc(ten):
	return io.open(os.path.join(BEP, ten), encoding="utf-8").read()


def _chay(than):
	"""Nạp đúng đoạn VGB_CAP..vgbCapDoi và vgbDanhBaNghiepVu của 02-trang-chu.js vào node."""
	s = _doc("02-trang-chu.js")
	a = s.index("var VGB_CAP = [")
	b = s.index("function vgbCapDoi(")  # gồm cả vgbGomKhac
	c = s.index("function vgbDanhBaNghiepVu(")
	d = s.index("\n}\n", c) + 3
	nen = _doc("00-nen.js")
	i = nen.index("function h(s)")
	ham_h = nen[i:nen.index("\n", i)]
	nhom = thu_gom_nhom_565._bang_nhom()["nhom"]
	ma = (ham_h + "\nfunction tcCuaQuyen() {} function tcCo(k) { return !!VGB_HUB[k]; } var VGB_HUB = {}; var VGB_O_RIENG = []; var VGB_NHOM = " + json.dumps(nhom) + ";\n" +
		s[a:b] + s[c:d] + "\nvar f = new Function(" + json.dumps(than) + ");\n")
	ma += "process.stdout.write(JSON.stringify(f()));"
	ra = subprocess.run(["node", "-e", ma], capture_output=True, check=True)
	return json.loads(ra.stdout.decode("utf-8"))


@ca("v914 gộp ô Bán hàng: bỏ 4 ô đã thành thẻ, giữ 4 ô bạn; từ v1217 bốn ô bạn nằm ở Đơn hàng và Sales hoặc Thu ngân POS")
def _():
	hai = {nh["k"]: nh["keys"] for nh in thu_gom_nhom_565._bang_nhom()["nhom"] if nh["k"] in ("BH", "TN")}
	co = set(hai["BH"]) | set(hai["TN"])
	la("hai phân hệ gộp lại vẫn đủ 23 ô như trước khi tách", len(co), 23)
	for k in GOP:
		dung("%s không còn là ô riêng" % k, k not in co)
	for k in BAN:
		dung("%s vẫn là ô" % k, k in co)


@ca("v914 thanh hai thẻ: đủ hai thẻ khi có quyền màn kia, rỗng khi không, thẻ đang đứng không bấm")
def _():
	kq = _chay(
		"VGB_HUB.DGQ = {}; VGB_HUB.TDW = {};"
		"var du = vgbCapMan('TDW'), nguoc = vgbCapMan('DGQ');"
		"delete VGB_HUB.DGQ; var thieu = vgbCapMan('TDW');"
		"return {du: du, nguoc: nguoc, thieu: thieu, la: vgbCapMan('POS'), cap: VGB_CAP};")
	du = kq["du"]
	dung("có thẻ Đơn đã trả bấm sang DGQ", 'data-vgbcap="DGQ"' in du and "Đơn đã trả" in du)
	dung("thẻ Thu tại quầy đang đứng, không mang data-vgbcap", 'aria-current="page"' in du and 'data-vgbcap="TDW"' not in du)
	dung("thẻ cao đủ 44 điểm, chữ 14", du.count("min-height:44px") == 2 and du.count("font-size:14px") == 2)
	dung("mở từ DGQ thì thẻ bấm là TDW", 'data-vgbcap="TDW"' in kq["nguoc"] and 'data-vgbcap="DGQ"' not in kq["nguoc"])
	la("không có quyền màn kia thì không có thanh", kq["thieu"], "")
	la("khoá không có cặp thì không có thanh", kq["la"], "")
	la("bốn cặp đúng anh chọn", [[p[0], p[2]] for p in kq["cap"]], [list(x) for x in zip(BAN, GOP)])
	for p in kq["cap"]:
		dung("chữ thẻ %s, %s tối đa 16 ký tự" % (p[1], p[3]), len(p[1]) <= 16 and len(p[3]) <= 16)


@ca("v914 ô đã gộp vẫn tìm được và ghim được, ghi phân hệ của ô bạn")
def _():
	kq = _chay(
		"VGB_HUB.BTM = {ten: 'Biên tập menu', mo: 'Menu'}; VGB_HUB.GMBQR = {ten: 'In QR tại bàn', mo: 'QR'};"
		"VGB_HUB.KBM = {ten: 'Kiểm bánh theo mùa', mo: ''};"
		"return vgbDanhBaNghiepVu();")
	theo = dict((x["k"], x) for x in kq)
	dung("In QR tại bàn có trong danh bạ", "GMBQR" in theo)
	la("In QR ghi phân hệ của Biên tập menu", theo.get("GMBQR", {}).get("phanHe"), theo.get("BTM", {}).get("phanHe"))
	dung("KBM có ten thì vẫn vào danh bạ dù chưa có ô bạn KBD", "KBM" in theo)
	dung("TDW không có quyền thì không vào danh bạ", "TDW" not in theo)
	la("không ô nào lặp hai lần", len(kq), len(theo))


@ca("v914 Codex #876 vòng 2: bốn ô đã gộp KHÔNG rơi xuống Cài đặt thành ô riêng, ô lạ vẫn rơi xuống như cũ")
def _():
	kq = _chay(
		"['KBD','KBM','DGQ','TDW','BSIKH','BGSI','BTM','GMBQR','OLAMOI'].forEach(function (k) { VGB_HUB[k] = {ten: k}; });"
		"vgbGomKhac(VGB_HUB, VGB_NHOM);"
		"return {cuoi: VGB_NHOM[VGB_NHOM.length - 1].keys, db: vgbDanhBaNghiepVu()};")
	for k in GOP:
		dung("%s không thành ô của phân hệ cuối" % k, k not in kq["cuoi"])
	dung("ô lạ chưa xếp vẫn rơi xuống phân hệ cuối", "OLAMOI" in kq["cuoi"])
	theo = dict((x["k"], x) for x in kq["db"])
	for ban, gop in zip(BAN, GOP):
		la("%s tìm ra dưới phân hệ của %s" % (gop, ban), theo.get(gop, {}).get("phanHe"), theo.get(ban, {}).get("phanHe"))
	la("ô bạn ở Bán hàng", theo.get("BTM", {}).get("phanHe"), "Đơn hàng và Sales")
	la("Đơn giao của quầy ở Thu ngân POS", theo.get("DGQ", {}).get("phanHe"), "Thu ngân POS")


@ca("v914 mọi màn của bốn cặp đặt thanh thẻ ở đầu thân màn")
def _():
	can = {
		"76-don-giao-quay.js": ["vgbCapMan('DGQ')", "vgbCapMan('TDW')"],
		"64-banh-si.js": ["vgbCapMan('BSIKH')", "vgbCapMan('BGSI')"],
		"66-goi-mon-tai-ban.js": ["vgbCapMan('GMBQR')"],
		"68-bien-tap-menu.js": ["vgbCapMan('BTM')"],
		"11-khach-ca-hop-dong.js": ["vgbCapMan('KBM')"],
	}
	for tep, ds in can.items():
		s = _doc(tep)
		for x in ds:
			dung("%s gọi %s" % (tep, x), x in s)
	kb = io.open(os.path.join(os.path.dirname(os.path.dirname(BEP)), "..", "trang", "kiem-banh.html"), encoding="utf-8").read()
	dung("trang Kiểm bánh có thẻ Bánh mùa trỏ /kiem-banh-theo-mua", 'href="/kiem-banh-theo-mua">Bánh mùa<' in kb)
	dung("go() đổi nấc khi chuyển thẻ", "if (VGB_THAY_NAC) { replace = true; VGB_THAY_NAC = false; }" in _doc("01-khung-app.js"))
