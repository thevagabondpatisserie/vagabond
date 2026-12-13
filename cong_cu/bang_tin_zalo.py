"""In bảng phân loại tin Zalo nội bộ (v802, anh Việt 13/12/2026, mục 2 Nhắc việc đã giao).

Đọc danh mục kenh_zalo.TIN và dò mã nguồn để biết mỗi tin: nhóm đề xuất (Việc cần làm, Cảnh báo
khẩn, Bản tin chỉ để biết, Lỗi kỹ thuật), có kiểm lại trước khi gửi không, link mở về đâu. Chỉ đọc,
không gửi gì. Dùng để cập nhật docs/nghiep-vu/tin-zalo-noi-bo.md.

Chạy:  python3 cong_cu/bang_tin_zalo.py > /tmp/bang.md
"""
import os
import re
import sys

GOC = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, GOC)

DA_MAU = {"ns_viec_nhac", "kho_chuyen_chua_nhan"}
NHOM = {"viec": "Việc cần làm", "canh_bao": "Cảnh báo khẩn", "thong_bao": "Bản tin", "ban_tin": "Bản tin", "phat_hanh": "Bản tin"}


def nhom_de_xuat(ma, loai):
	"""THUẦN: nhóm đề xuất của một tin. Tin hệ thống (ht_) là lỗi kỹ thuật, trừ bản tin phát hành."""
	if ma.startswith("ht_") and loai != "phat_hanh":
		return "Lỗi kỹ thuật"
	return NHOM.get(loai, "Bản tin")


def do_nguon():
	"""{mã tin: {"kiem": set, "link": set}} dò từ các lệnh gửi trong vagabond/*.py."""
	ra = {}
	thu = os.path.join(GOC, "vagabond")
	for ten in sorted(os.listdir(thu)):
		if not ten.endswith(".py"):
			continue
		src = open(os.path.join(thu, ten), encoding="utf-8").read()
		for m in re.finditer(r'ma_tin\s*=\s*"([a-z_]+)"', src):
			cua = src[max(0, m.start() - 700):m.end() + 300]
			x = ra.setdefault(m.group(1), {"kiem": set(), "link": set(), "tep": set()})
			x["tep"].add(ten)
			for k in re.findall(r'kiem\s*=\s*"([a-z_]+)"', cua):
				x["kiem"].add(k)
			if "nhac_viec.link" in cua:
				x["link"].add("Việc được nhắc (đúng tập)")
			for d in re.findall(r'lien_ket_app\.link\("(/[a-z0-9-]+)', cua):
				x["link"].add("app " + d)
			for d in re.findall(r'(?:_url|get_url|link|duong_app)\(\s*"(/[^"%?]*)', cua):
				if d.startswith("/app/"):
					x["link"].add("Desk %s (đổi sang màn app nếu có bản đồ)" % d.rstrip("/"))
				else:
					x["link"].add("app " + d)
	return ra


def main():
	from vagabond.khung.kiem_thu.nen import gia_lap
	f = gia_lap()
	if not hasattr(f.utils, "get_url"):
		f.utils.get_url = lambda *a, **k: ""
	from vagabond import kenh_zalo as kz
	nguon = do_nguon()
	print("| Mã | Bộ phận | Tin | Gửi khi | Nhóm đề xuất | Kiểm lại trước khi gửi | Link mở | Mẫu Việc cần làm |")
	print("|---|---|---|---|---|---|---|---|")
	for ma, (bp, ten, gt, loai, _cd) in kz.TIN.items():
		x = nguon.get(ma, {"kiem": set(), "link": set()})
		kiem = ", ".join(sorted(k for k in x["kiem"] if k in kz.DIEU_KIEN)) or "Không"
		if ma in DA_MAU:
			x["link"] = {"Việc được nhắc (đúng tập)"}
		link = "; ".join(sorted(x["link"])) or "Chưa dò được, đọc tay"
		nhom = nhom_de_xuat(ma, loai)
		mau = "Đã chuyển (v802)" if ma in DA_MAU else ("Chờ chuyển" if nhom == "Việc cần làm" else "Không áp dụng")
		print("| %s | %s | %s | %s | %s | %s | %s | %s |" % (ma, bp, ten, gt.replace("|", "/"), nhom, kiem, link, mau))


if __name__ == "__main__":
	main()
