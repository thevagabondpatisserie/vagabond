"""Đo các lượt Bench gần nhất từ GitHub Actions (#1120), để so trước và sau.

	python3 cong_cu/do_bench.py                 # 100 lượt gần nhất
	python3 cong_cu/do_bench.py --nhanh ten     # chỉ một nhánh
	python3 cong_cu/do_bench.py --tu 2026-12-29 # từ ngày, giờ UTC

Chỉ đọc, qua `gh api`. Mốc chính là từ lúc job được tạo tới lúc PR hiện dấu đỏ.
"""

import argparse
import json
import math
import subprocess
from collections import defaultdict
from concurrent.futures import ThreadPoolExecutor
from datetime import datetime

BUOC = ("Dung bench", "Chay som", "Chay ca tich hop", "Mo nam man")


def giay(tu, den):
	return (datetime.fromisoformat(den.replace("Z", "+00:00"))
		- datetime.fromisoformat(tu.replace("Z", "+00:00"))).total_seconds()


def phan_vi(so, p):
	"""Phân vị theo hạng gần nhất: luôn là một số đã đo, không nội suy."""
	so = sorted(so)
	return so[max(0, math.ceil(p * len(so)) - 1)]


def trung_vi(so):
	so = sorted(so)
	return (so[len(so) // 2] + so[(len(so) - 1) // 2]) / 2


def gom(luot):
	"""luot: [(kết luận, sha, job)]. Trả về {tên dòng: danh sách giây}."""
	ra = defaultdict(list)
	for ket, _, j in luot:
		if not j.get("completed_at") or not j.get("started_at"):
			continue
		ra["phút máy, " + ket].append(giay(j["started_at"], j["completed_at"]))
		if ket == "cancelled":
			continue
		ra["chờ runner"].append(giay(j["created_at"], j["started_at"]))
		ra["cả job, " + ket].append(giay(j["created_at"], j["completed_at"]))
		for s in j["steps"]:
			if s.get("conclusion") == "skipped" or not s.get("completed_at"):
				continue
			for b in BUOC:
				if s["name"].startswith(b):
					ra["bước " + b].append(giay(s["started_at"], s["completed_at"]))
			if s.get("conclusion") == "failure":
				ra["đỏ ở bước " + s["name"]].append(giay(j["created_at"], j["completed_at"]))
	return dict(ra)


def goi(duong):
	return json.loads(subprocess.run(["gh", "api", duong], check=True, capture_output=True, text=True).stdout)


def main():
	p = argparse.ArgumentParser()
	p.add_argument("--repo", default="thevagabondpatisserie/vagabond")
	p.add_argument("--nhanh")
	p.add_argument("--tu")
	a = p.parse_args()
	q = "per_page=100" + ("&branch=" + a.nhanh if a.nhanh else "") + ("&created=>=" + a.tu if a.tu else "")
	chay = [r for r in goi("repos/%s/actions/workflows/bench-tich-hop.yml/runs?%s" % (a.repo, q))["workflow_runs"]
		if r["status"] == "completed"]

	def job(r):
		js = goi("repos/%s/actions/runs/%s/jobs" % (a.repo, r["id"]))["jobs"]
		return (r["conclusion"], r["head_sha"], js[0]) if js else None
	with ThreadPoolExecutor(8) as h:
		luot = [x for x in h.map(job, chay) if x]
	print("%d lượt đã xong" % len(luot))
	print("| Đoạn | Số lượt | Trung vị (phút) | p95 | Tổng |\n|---|---|---|---|---|")
	for ten, so in sorted(gom(luot).items()):
		print("| %s | %d | %.1f | %.1f | %.0f |" % (ten, len(so), trung_vi(so) / 60, phan_vi(so, .95) / 60, sum(so) / 60))


if __name__ == "__main__":
	main()
