"""Ca kiểm v1271: logo app theo dịp, số thông báo ở góc biểu tượng app (anh Việt 31/12/2026).

Phần thuần ở đây; app và service worker chạy thật trong hanh_vi/so_goc_logo_dip_1271.js; /manifest.json và /sw.js
trên Frappe thật ở kiem_that/thu_logo_dip_1271.py."""

import json
import struct
import subprocess
from pathlib import Path
from unittest.mock import patch

from vagabond import giao_dien as gd
from vagabond import logo_dip as L
from vagabond.khung.kiem_thu.nen import ca, dung, la
from vagabond.khung.kiem_thu.thu_giao_dien_ui_b import _FrappeGia, _voi

GOI = Path(__file__).resolve().parents[2]


@ca("v1271 ngày đầu và ngày cuối đều đổi logo, hôm trước và hôm sau thì logo thường; ngày rỗng không làm hỏng")
def _ngay():
	la("Tết", [(L.dip_ngay(x) or {}).get("ma") for x in ("2026-12-30", "2026-12-31", "2027-02-06", "2027-02-20", "2027-02-21", "", None)],
		[None, "tet-2027", "tet-2027", "tet-2027", None, None, None])
	la("có giờ kèm theo", L.dip_ngay("2027-02-20 23:59:59")["ma"], "tet-2027")


@ca("v1271 mỗi dịp: ngày đúng thứ tự, không chồng dịp khác, đủ ảnh đúng cỡ; bản khai trỏ tới tệp có thật")
def _anh():
	goc = json.loads((GOI / "www" / "manifest.json").read_text(encoding="utf-8"))
	truoc = ""
	for d in sorted(L.DIP, key=lambda x: x["tu"]):
		dung("thứ tự ngày " + d["ma"], truoc < d["tu"] <= d["den"])
		truoc = d["den"]
		for t in L.TEP:
			b = (GOI / "public" / "pwa" / "dip" / d["ma"] / t).read_bytes()
			dung(t + " là PNG dưới 150 KB", b[:8] == b"\x89PNG\r\n\x1a\n" and len(b) < 150000)
			if t.startswith("icon-"):
				co = int(t.split("-")[1].split(".")[0])
				la("cỡ " + t, struct.unpack(">II", b[16:24]), (co, co))
		m = L.manifest_dip(goc, d)
		la("mọi mục khác giữ nguyên", {k: v for k, v in m.items() if k != "icons"}, {k: v for k, v in goc.items() if k != "icons"})
		la("cỡ và kiểu giữ nguyên", [(i["sizes"], i["purpose"]) for i in m["icons"]], [(i["sizes"], i["purpose"]) for i in goc["icons"]])
		for i, cu in zip(m["icons"], goc["icons"]):
			dung("địa chỉ khác logo thường và có tệp", i["src"] != cu["src"] and (GOI / "public" / i["src"].replace("/assets/vagabond/", "")).exists())
	dung("bản khai gốc không bị sửa theo", all("/dip/" not in i["src"] for i in goc["icons"]))


@ca("v1271 đầu trang app: trong dịp có thẻ khai dịp và ảnh cho iPhone, ngoài dịp không chèn gì")
def _dau():
	la("ngoài dịp", L.dau_trang(None), "")
	s = L.dau_trang(L.DIP[0])
	dung("hai thẻ", 'name="vgb-dip" content="tet-2027"' in s and 'rel="apple-touch-icon"' in s and "/pwa/dip/tet-2027/icon-180.png" in s)


@ca("v1271 trang /bep: trong dịp có khai dịp; ngoài dịp, trang khác hay đọc lịch dịp hỏng thì trang vẫn ra, giao diện không đổi")
def _trang():
	def dau(dip, route="bep"):
		gia = _FrappeGia({"tat_khan_cap": 0, "bat_chung": 1, "rieng": []}, "quay@vagabond.vn")
		with patch.object(L, "dip_hom_nay", dip):
			return _voi(gia, lambda: gd.ngu_canh({"doctype": "Web Page", "route": route})).get("head_include", "")

	def _hong():
		raise ValueError("giả lập hỏng")
	thuong = dau(lambda: None)
	dung("ngoài dịp", "vgb-dip" not in thuong and "classList.add('ui-b')" in thuong)
	la("trong dịp: phần cũ y nguyên, thêm khai dịp", dau(lambda: L.DIP[0]), thuong + "\n" + L.dau_trang(L.DIP[0]))
	la("hỏng", dau(_hong), thuong)
	la("trang khác", dau(lambda: L.DIP[0], "banh"), "")


@ca("v1271 sw.js không có dấu mở ngoặc của Jinja: Frappe dựng tệp www qua Jinja, có là hỏng cả thông báo đẩy")
def _jinja():
	s = (GOI / "www" / "sw.js").read_text(encoding="utf-8")
	la("dấu lạ", [x for x in ("{{", "{%", "{#") if x in s], [])


@ca("v1271 hành vi: số ở góc theo chuông, theo tin đẩy, đăng xuất thì xoá; hình dịp ở Trang chủ")
def _hanh_vi():
	r = subprocess.run(["node", str(GOI / "khung" / "kiem_thu" / "hanh_vi" / "so_goc_logo_dip_1271.js")], capture_output=True, text=True, timeout=180)
	dung("node: " + (r.stdout + r.stderr)[-1500:], r.returncode == 0)
