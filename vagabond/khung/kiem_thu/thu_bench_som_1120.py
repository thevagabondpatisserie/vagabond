"""#1120: bench báo ca đỏ sớm mà không nới cổng.

Chạy chính `kiem_that/nen.py` với Frappe giả rồi cho `bench_thu/chay_ci.hai_luot` lái, để
chứng minh: xanh vẫn phải đủ hai lượt mọi ca; đỏ lượt một thì lượt hai chỉ chạy lại ca đỏ
và job vẫn đỏ; ca chạy lại mà xanh không cứu được job.
"""
import importlib.util
import json
import subprocess
import sys
import tempfile
from pathlib import Path
from unittest.mock import patch

from vagabond.khung.bench_thu import bao_do, chon_ca
from vagabond.khung.kiem_thu import thu_cach_ly_793 as c793
from vagabond.khung.kiem_thu.nen import ca, dung, la

GOC = Path(__file__).resolve().parents[3]


class _Nen:
    """Cho mã chạy thấy nen như một mô đun, đọc đúng biến toàn cục đang sống."""

    def __init__(self, n):
        self.__dict__["n"] = n

    def __getattr__(self, k):
        return self.n[k]


def _dung(*cac_ca):
    """Nạp nen thật và chay_ci thật trên Frappe giả. cac_ca: (tên, mô đun, hàm nhận nen)."""
    f, n = c793._nap()
    spec = importlib.util.spec_from_file_location("chay_ci_thu", GOC / "vagabond/khung/bench_thu/chay_ci.py")
    ci = importlib.util.module_from_spec(spec)
    with patch.dict(sys.modules, {"frappe": f}):
        spec.loader.exec_module(ci)
    n["CA"].clear()
    dem = {}
    for ten, mo_dun, than in cac_ca:
        def ham(ten=ten, than=than):
            dem[ten] = dem.get(ten, 0) + 1
            than(n, dem[ten])
        ham.__module__ = "vagabond.khung.kiem_that." + mo_dun
        n["CA"].append((ten, ham))
    in_ra = []
    so = bao_do.SoGio(in_ra=lambda c, **k: in_ra.append(c))
    return ci, _Nen(n), so, dem, in_ra


def xanh(n, lan):
    n["la"]("số", 1, 1)


def do_mai(n, lan):
    n["la"]("tiền", 1, 2)


def do_lan_dau(n, lan):
    n["la"]("tiền", lan, 2)


def do_lan_hai(n, lan):
    n["la"]("trạng thái còn sót", lan, 1)


def _chay(*cac_ca):
    ci, nen, so, dem, in_ra = _dung(*cac_ca)
    ghi = []
    goc = list(nen.CA)
    ket = ci.hai_luot(nen, lambda im: nen.chay_het(im=im), so, lambda luot, kq: ghi.append(luot))
    la("danh sách ca trả đúng như cũ", nen.CA, goc)
    la("ghi đủ hai lượt", ghi, [1, 2])
    return ci.dat_hai_luot(ket, len(goc)), ket, so, dem, in_ra


@ca("#1120 cổng: xanh thì hai lượt đều chạy đủ mọi ca")
def _xanh_du_hai_luot():
    dat, ket, so, dem, in_ra = _chay(("a", "thu_a", xanh), ("b", "thu_b", xanh))
    dung("đạt", dat)
    la("mỗi ca hai lần", dem, {"a": 2, "b": 2})
    la("lượt hai không rút gọn", ket[1]["chi_chay_lai_ca_do"], False)
    la("không báo gì", in_ra, [])


@ca("#1120 cổng: đỏ lượt một thì lượt hai chỉ chạy lại ca đỏ, job vẫn đỏ")
def _do_luot_mot():
    dat, ket, so, dem, in_ra = _chay(("a", "thu_a", xanh), ("x", "thu_x", do_mai), ("b", "thu_b", xanh))
    dung("không đạt", not dat)
    la("chỉ ca đỏ chạy lại", dem, {"a": 1, "x": 2, "b": 1})
    la("báo đúng một lần dù đỏ hai lượt", len(in_ra), 1)
    dung("gắn đúng tệp ca", in_ra[0].startswith("::error file=vagabond/khung/kiem_that/thu_x.py,"))


@ca("#1120 cổng: ca đỏ lượt một mà xanh khi chạy lại KHÔNG làm job xanh")
def _khong_cuu():
    dat, ket, so, dem, _ = _chay(("a", "thu_a", xanh), ("x", "thu_x", do_lan_dau))
    la("lượt hai xanh", ket[1]["hong"], 0)
    dung("job vẫn đỏ", not dat)


@ca("#1120 cổng: trạng thái còn sót giữa hai lượt vẫn bị bắt")
def _sot_trang_thai():
    dat, ket, so, dem, in_ra = _chay(("a", "thu_a", xanh), ("x", "thu_x", do_lan_hai))
    la("lượt một xanh, lượt hai đỏ", [k["hong"] for k in ket], [0, 1])
    dung("job đỏ", not dat)
    la("vẫn báo tại chỗ", len(in_ra), 1)


@ca("#1120 cổng: lượt rút gọn không bao giờ được tính là đủ ca")
def _rut_gon_khong_du():
    ci, *_ = _dung()
    la("thiếu ca", ci.dat_hai_luot([{"da_chay": 5, "hong": 0}, {"da_chay": 1, "hong": 0}], 5), False)
    la("một lượt", ci.dat_hai_luot([{"da_chay": 5, "hong": 0}], 5), False)
    la("đủ", ci.dat_hai_luot([{"da_chay": 5, "hong": 0}] * 2, 5), True)


@ca("#1120 báo tại chỗ: ca đỏ được in trước khi ca sau chạy, ca nổ cũng vậy")
def _bao_ngay():
    thay = []

    def no(n, lan):
        raise ValueError("vỡ")
    ci, nen, so, dem, in_ra = _dung(("x", "thu_x", no), ("sau", "thu_b", lambda n, lan: thay.append(list(in_ra))))
    with bao_do.theo_doi(nen, so, 1):
        kq = nen.chay_het(im=1)
    la("nen vẫn thấy ca nổ", bao_do.ca_do(kq), ["x"])
    la("lúc ca sau chạy đã có một dòng đỏ", len(thay[0]), 1)
    dung("có câu lỗi", "ValueError: vỡ" in thay[0][0])


@ca("#1120 bước sớm: hết giờ thì ca còn lại được ghi là bỏ qua, không giả là xanh")
def _het_gio():
    ci, nen, so, dem, _ = _dung(("a", "thu_a", xanh), ("b", "thu_b", xanh))
    dong_ho = iter(range(0, 1000, 10))
    so.dong_ho = lambda: next(dong_ho)
    with bao_do.theo_doi(nen, so, "sớm", tran_giay=15):
        nen.chay_het(im=1)
    la("chỉ ca đầu chạy", dem, {"a": 1})
    la("ca sau ghi bỏ qua", so.bo_qua(), ["b"])
    dung("tóm tắt nói rõ", "để lại cho lượt đầy đủ" in bao_do.tom_tat("t", so, {}, bao_do.cach_chay_lai))


@ca("#1120 báo đỏ: chữ trong lỗi không thành lệnh của GitHub")
def _thoat_lenh():
    d = bao_do.dong_bao("ca, 100%", "vagabond.khung.kiem_that.thu_x", ["x\n::set-output name=a::b"], 3)
    la("một dòng duy nhất", d.count("\n"), 0)
    dung("dấu phẩy trong tên không cắt thuộc tính", "ca%2C 100%25" in d)


@ca("#1120 phân loại gợi ý: môi trường, mã ném, ca ném, khác kỳ vọng")
def _phan_loai():
    khung = 'File "/w/vagabond/vagabond/khung/kiem_that/thu_x.py", line 3, in f'
    ma = 'File "/w/vagabond/vagabond/ban_hang.py", line 9, in g'
    pl = bao_do.phan_loai
    la("khoá", pl(["(1205, 'Lock wait timeout exceeded')"]), "môi trường hoặc tranh khoá")
    la("mã", pl([khung + "\n" + ma + "\nKeyError: 1"]), "mã ném lỗi")
    la("ca", pl([khung + "\nKeyError: 1"]), "ca kiểm ném lỗi")
    dung("kỳ vọng", pl(["tiền: được 1 ¦ mong 2"]).startswith("kết quả khác kỳ vọng"))
    la("số 1205 trong tiền không phải khoá", pl(["tiền: được 1205 ¦ mong 2"])[:7], "kết quả")


@ca("#1120 chọn ca: ca của PR đứng đầu, rồi ca gọi mô đun đổi, kể cả qua chuỗi và doctype")
def _chon():
    nguon = {
        "thu_cu": "import frappe\n",
        "thu_goi": "def f():\n\tfrom vagabond import mo_dun_gia\n",
        "thu_chuoi": "frappe.call('vagabond.mo_dun_gia.lap')\n",
        "thu_bang": "frappe.new_doc('Vagabond Don')\n",
        "thu_gan_ten": "from vagabond import mo_dun_gia_khac\n",
        "thu_moi": "x = 1\n",
    }
    doi = ["vagabond/mo_dun_gia.py", chon_ca.CA_THAT + "thu_moi.py", chon_ca.CA_THAT + "cua.py",
        "vagabond/vagabond/doctype/vagabond_don/vagabond_don.json"]
    chon = chon_ca.chon(doi, nguon, {doi[3]: "Vagabond Don"})
    la("ca của PR trước", chon[0], "thu_moi")
    la("đủ ca liên quan, không lấy tên gần giống", sorted(chon[1:]), ["thu_bang", "thu_chuoi", "thu_goi"])
    la("đổi riêng cua.py thì không chọn gì", chon_ca.chon([chon_ca.CA_THAT + "cua.py"], nguon), [])
    la("chỉ đổi tài liệu", chon_ca.chon(["docs/a.md"], nguon), [])


@ca("#1120 chọn ca: đọc được mọi tệp ca đang có và chọn đúng tệp thật")
def _chon_that():
    nguon = chon_ca.doc_nguon_ca(GOC)
    dung("không lẫn khung", not set(nguon) & chon_ca.KHONG_PHAI_CA)
    chon = chon_ca.chon(["vagabond/quyen_vao.py"], nguon)
    can = chon_ca.CA_CAN_THU_TU
    dung("tệp để lại cho lượt đầy đủ vẫn có thật", can <= set(nguon))
    la("ca cần thứ tự không chạy sớm, kể cả khi PR sửa nó", chon_ca.chon([chon_ca.CA_THAT + m + ".py" for m in can], nguon), [])
    dung("đổi quyen_vao thì có ca quyền vào phân hệ", "thu_quyen_vao_b2a" in chon)


@ca("#1120 diff: main đi trước không bị tính là tệp của PR")
def _diff():
    with tempfile.TemporaryDirectory() as g:
        def git(*a):
            subprocess.run(["git", "-C", g, "-c", "user.name=a", "-c", "user.email=a@example.com",
                "-c", "commit.gpgsign=false", *a], check=True, capture_output=True)

        def them(ten):
            (Path(g) / ten).write_text(ten, encoding="utf-8")
            git("add", "-A")
            git("commit", "-qm", ten)
        git("init", "-qb", "main")
        them("goc.py")
        git("switch", "-qc", "nhanh")
        them("tệp của pr.py")
        git("switch", "-q", "main")
        them("cua_main.py")
        la("chỉ tệp của nhánh", chon_ca.tep_doi_cua(g, "main", "nhanh"), ["tệp của pr.py"])


@ca("#1120 lưu số đo: tệp JSON, dòng log và bảng tóm tắt")
def _luu():
    ci, nen, so, dem, _ = _dung(("x | y", "thu_x", do_mai))
    with bao_do.theo_doi(nen, so, 1):
        kq = nen.chay_het(im=1)
    with tempfile.TemporaryDirectory() as g:
        noi = Path(g) / "tom-tat.md"
        with patch.dict("os.environ", {"GITHUB_STEP_SUMMARY": str(noi), "GITHUB_RUN_ID": "7",
                "GITHUB_REPOSITORY": "a/b"}), patch("builtins.print"):
            loi = {d["ca"]: d["loi"] for d in kq["ket_qua"]}
            bao_do.luu(g, "thu", so, bao_do.tom_tat("Bước", so, loi, bao_do.cach_chay_lai))
        la("một dòng đo", len(json.loads((Path(g) / "gio-thu.json").read_text(encoding="utf-8"))), 1)
        chu = noi.read_text(encoding="utf-8")
    for moc in ("x \\| y", "VGB_CA_SOM=thu_x", "/a/b/actions/runs/7", "khác kỳ vọng"):
        dung("tóm tắt có " + moc, moc in chu)


@ca("#1120 công cụ đo: lượt huỷ không lẫn vào thời gian, bước bị bỏ qua không tính")
def _do_bench():
    spec = importlib.util.spec_from_file_location("do_bench_thu", GOC / "cong_cu/do_bench.py")
    db = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(db)

    def job(phut, buoc):
        return {"created_at": "2026-01-01T00:00:00Z", "started_at": "2026-01-01T00:01:00Z",
            "completed_at": "2026-01-01T00:%02d:00Z" % phut, "steps": buoc}
    b = [{"name": "Chay som ca", "conclusion": "failure", "started_at": "2026-01-01T00:02:00Z",
        "completed_at": "2026-01-01T00:04:00Z"},
        {"name": "Mo nam man", "conclusion": "skipped", "started_at": "2026-01-01T00:04:00Z",
        "completed_at": "2026-01-01T00:04:00Z"}]
    ra = db.gom([("failure", "s1", job(5, b)), ("cancelled", "s2", job(3, []))])
    la("cả job đỏ tính từ lúc tạo", ra["cả job, failure"], [300.0])
    la("đỏ ở đúng bước", ra["đỏ ở bước Chay som ca"], [300.0])
    la("bước bỏ qua không có số", "bước Mo nam man" in ra, False)
    la("lượt huỷ chỉ vào phút máy", (ra["phút máy, cancelled"], "cả job, cancelled" in ra), ([120.0], False))
    la("trung vị và p95", (db.trung_vi([4, 1, 2, 3]), db.phan_vi(range(1, 21), .95)), (2.5, 19))
