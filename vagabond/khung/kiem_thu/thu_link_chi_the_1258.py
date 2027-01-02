# -*- coding: utf-8 -*-
"""v1258 Link OnePay app tạo ra chỉ nhận thẻ.

Anh Việt 30/12/2026: khách mở link thẻ, trang OnePay có sẵn mã VietQR riêng nên khách chuyển khoản vào đó. Tiệm mất phí,
tiền về chậm, SePay không thấy. Ca kiểm giữ: mọi cửa tạo giao dịch đều gửi cổng đúng một loại thẻ, kể cả khi trang của
khách mở từ trước bản này (không gửi loại thẻ); thẻ ATM nội địa và thẻ quốc tế đều còn đường trả."""

import ast
import json
import pathlib
import re
import subprocess
from unittest.mock import patch

from vagabond import onepay as op
from vagabond import onepay_dat as od
from vagabond import the_so_don as T
from vagabond import thanh_toan_web as tw
from vagabond.khung.kiem_thu import thu_onepay_dat_637 as d6
from vagabond.khung.kiem_thu import thu_thanh_toan_web_638 as w6
from vagabond.khung.kiem_thu import thu_the_so_don_1085 as s1
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOI = pathlib.Path(op.__file__).parent
# Loại thẻ trang gửi lên -> loại thẻ cổng nhận.
MONG = ((None, "INTERNATIONAL"), ("", "INTERNATIONAL"), ("card", "INTERNATIONAL"), ("atm", "DOMESTIC"), ("QR", "INTERNATIONAL"), (["atm"], "INTERNATIONAL"))


def _the_trong(url):
	return re.findall(r"vpc_CardList=([^&]*)", url)


@ca("v1258 đơn VGB (sổ đơn): cổng luôn nhận đúng một loại thẻ theo nút khách bấm; trang cũ không gửi loại thì thẻ quốc tế, không để trống")
def _so_don():
	for the, mong in MONG:
		vet = []
		that = op.tham_so_tra
		s = s1._So()
		# _chay của ca v1085 thay tham_so_tra bằng bản giả; bọc card_list_cua để đọc đúng giá trị cửa này gửi đi.
		goc = op.card_list_cua
		with patch.object(op, "card_list_cua", lambda *a: vet.append(goc(*a)) or vet[-1]):
			_r, loi = s1._chay(s, lambda: T.tao_gd(s1.MA, "0" * 16, the))
		la("%r" % (the,), (vet, loi), ([mong], []))
		dung("trả lại hàm thật", op.tham_so_tra is that)


@ca("v1258 đơn đặt trước (TKR, CHT): địa chỉ sang cổng có đúng một vpc_CardList theo nút khách bấm")
def _don_dat():
	for the, mong in MONG:
		vat = d6._vat(d6._Db([]), []) + [patch.object(od, "tim_don", lambda ma, k: "SO-2"),
			patch.object(od, "link_don", lambda ma: "https://vagabond.test/tra-the/" + ma), patch.object(op, "dung_duoc", return_value=True)]
		la("%r" % (the,), _the_trong(d6._chay(vat, lambda: op.tao_gd("TKR26110002", "a" * 16, the))["url"]), [mong])


@ca("v1258 đơn web: theo nút khách bấm; trang không hỏi thì theo cách đã chọn lúc đặt; đơn chọn chuyển khoản rồi đổi sang thẻ cũng không mở cổng trống")
def _don_web():
	for luc_dat, the, mong in (("atm", None, "DOMESTIC"), ("card", None, "INTERNATIONAL"), ("bank", None, "INTERNATIONAL"), ("bank", "atm", "DOMESTIC"),
			("atm", "card", "INTERNATIONAL"), ("", None, "INTERNATIONAL")):
		dbg = w6._Db([w6._dw(thanh_toan=luc_dat)])
		with patch.object(op, "khoa_phieu", lambda ma: "abcdef0123456789"), patch("vagabond.ten_mien.link_khach", lambda d: "https://order.test" + d):
			r = w6._chay(w6._vat(dbg), lambda: tw.tao_gd(w6.MA, "abcdef0123456789", the))
		la("lúc đặt %r, bấm %r" % (luc_dat, the), _the_trong(r["url"]), [mong])


@ca("v1258 cửa chung chuyển đủ loại thẻ cho từng loại đơn; không còn chỗ nào gọi tham_so_tra mà quên card_list")
def _moi_cua():
	for mo, ma in ((od, "TKR26110002"), (tw, w6.MA), (T, s1.MA)):
		vet = []
		with patch.object(mo, "tao_gd", lambda m, k, the=None: vet.append(the) or {"url": "u"}):
			op.tao_gd(ma, "0" * 16, "atm")
			op.tao_gd(ma, "0" * 16)
		la(mo.__name__, vet, ["atm", None])
	so = 0
	for tep in sorted(GOI.glob("*.py")):
		for nut in ast.walk(ast.parse(tep.read_text(encoding="utf-8"))):
			if isinstance(nut, ast.Call) and getattr(nut.func, "attr", getattr(nut.func, "id", "")) == "tham_so_tra":
				so += 1
				dung("%s:%d gửi card_list" % (tep.name, nut.lineno), any(k.arg == "card_list" for k in nut.keywords))
	la("đủ bốn cửa", so, 4)


JS = r"""
const ma = process.argv[1], nut = {}, gui = [], nghe = {};
for (const i of ['nut-the', 'nut-atm', 'bao']) nut[i] = {disabled: false, textContent: ''};
const document = {getElementById: i => nut[i] || null, querySelector: () => ({content: 'c'})};
const location = {href: ''}, window = {addEventListener: (t, f) => { nghe[t] = f; }};
let dap = {};
const fetch = async (u, o) => { gui.push(o.body); return {json: async () => dap}; };
const nghi = () => new Promise(r => setTimeout(r, 5));
(async () => {
  new Function('document', 'location', 'window', 'fetch', ma)(document, location, window, fetch);
  const ra = {};
  nut['nut-atm'].onclick(); ra.khoa = [nut['nut-the'].disabled, nut['nut-atm'].disabled]; await nghi();
  ra.loi = [nut['nut-the'].disabled, nut['nut-atm'].disabled, nut.bao.textContent.includes('Chưa tạo được')];
  dap = {message: {url: 'https://cong.test/x'}};
  nut['nut-the'].onclick(); await nghi(); ra.di = location.href;
  nghe.pageshow({persisted: true}); ra.quay_lai = [nut['nut-the'].disabled, nut['nut-atm'].disabled];
  ra.gui = gui.map(b => new URLSearchParams(b).get('the'));
  process.stdout.write(JSON.stringify(ra));
})();
"""


@ca("v1258 trang trả thẻ của phiếu công nợ, đơn đặt trước: hai nút, bấm nút nào gửi loại thẻ đó; lỗi hay bấm Quay lại thì mở khoá cả hai nút")
def _trang_tra_the():
	trang = (GOI / "www" / "tra-the.html").read_text(encoding="utf-8")
	ma = re.search(r"<script>(.*?)</script>", trang, re.S).group(1)
	ma = ma.replace("{{ ma | tojson }}", '"DNTT261100002"').replace("{{ k | tojson }}", '"%s"' % ("0" * 16))
	r = subprocess.run(["node", "-e", JS, ma], capture_output=True, text=True, timeout=30)
	la("node chạy được", (r.returncode, r.stderr), (0, ""))
	la("thao tác", json.loads(r.stdout), {"khoa": [True, True], "loi": [False, False, True], "di": "https://cong.test/x", "quay_lai": [False, False], "gui": ["atm", "card"]})
