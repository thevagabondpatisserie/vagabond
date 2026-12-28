"""#793 P0: cách ly bộ kiểm tích hợp khỏi môi trường, Cài đặt, hàng đợi, thư và mạng thật.

Chạy chính `kiem_that/nen.py` và `kiem_that/cua.py` với Frappe giả (cùng cách của
thu_cach_ly_243) để chứng minh:
- cửa chạy chặn trước lần ghi khi site chưa được đánh dấu là site thử;
- ca ghi Cài đặt (tabSingles) mà điểm lưu không lùi được thì ca đỏ, lượt không sạch;
- `singles_rieng` đưa mọi câu đọc, ghi Cài đặt sang tên giả, dòng thật không bị chạm;
- trong ca, tác vụ nền chỉ được ghi lại, gọi ra ngoài bị chặn, thư câm, kể cả khi ca nổ
  giữa chừng; sau ca mọi thứ trả về như cũ.
"""
import ast
import sys
from types import ModuleType, SimpleNamespace
from unittest.mock import patch

from vagabond.khung.kiem_thu.nen import ca, la, dung
from vagabond.khung.kiem_thu import thu_cach_ly_243 as c243
from vagabond.khung.kiem_that import cach_ly_thuan as clt

TEP = c243.TEP
CD = "Vagabond Cai Dat Nhan Su"


class CSDLCaiDat(c243.CSDL):
    """CSDL giả có thêm bảng tabSingles. `ro_ri=True` giả lập dòng Cài đặt bị ghi mà
    điểm lưu không lùi được (ví dụ một commit lọt hay một kết nối khác)."""

    def __init__(self, ro_ri=False):
        super().__init__()
        self.singles = {(CD, "email_phong_nhan_su"): "that@example.com"}
        self.ro_ri = ro_ri
        self.cau = []

    def sql(self, query, values=(), *a, **kw):
        cau = query.lower().strip()
        self.cau.append((query, values))
        if "tabsingles" in cau:
            if cau.startswith("select doctype, field, value"):
                return [(d, f, v) for (d, f), v in sorted(self.singles.items())]
            if cau.startswith("select field, value"):
                return [(f, v) for (d, f), v in sorted(self.singles.items()) if d == values[0]]
            if cau.startswith("insert"):
                self.singles[(values[0], values[1])] = values[2]
                if not self.ro_ri:
                    self.du_lieu[("Singles", values[0], values[1])] = 1
                return ()
            if cau.startswith("delete"):
                for k in [k for k in self.singles if k[0] == values[0]]:
                    self.singles.pop(k)
                return ()
        r = super().sql(query, *((values,) if values else ()), *a, **kw)
        if cau.startswith("savepoint "):
            self.moc_sg = dict(self.singles)
        elif cau.startswith("rollback to savepoint ") and not self.ro_ri:
            self.singles = dict(self.moc_sg)
        return r


def _nap(ro_ri=False, them=None):
    f, n = c243._nap()
    f.db = CSDLCaiDat(ro_ri)
    f.get_all = lambda *a, **k: [CD]
    f.don_cache = []
    f.clear_cache = lambda doctype=None: f.don_cache.append(doctype)
    goi = []
    f.enqueue = lambda *a, **k: goi.append(a)
    f.goi_that = goi
    if them:
        them(f)
    return f, n


@ca("#793 cửa chạy: site chưa đánh dấu là site thử thì chặn trước lần ghi; chỉ nhận giá trị bật rõ ràng")
def _cong_moi_truong():
    for conf, mong in (({}, False), ({"vagabond_bench_thu": 0}, False), ({"vagabond_bench_thu": ""}, False),
                       ({"vagabond_bench_thu": None}, False), ({"vagabond_bench_thu": 1}, True),
                       ({"vagabond_bench_thu": "1"}, True), (None, False)):
        la("môi trường %r" % (conf,), clt.moi_truong_thu(conf)[0], mong)
    # Chạy chính thân _chan của cua.py với Frappe giả: chưa đánh dấu thì ném lỗi, chưa ghi gì.
    cay = ast.parse((TEP.parent / "cua.py").read_text())
    ham = next(x for x in cay.body if isinstance(x, ast.FunctionDef) and x.name == "_chan")

    class Chan(Exception):
        pass

    def nem(c):
        raise Chan(c)
    for conf, mong_chan in (({}, True), ({"vagabond_bench_thu": 1}, False)):
        ns = {"QUYEN": ("System Manager",), "clt": clt,
              "frappe": SimpleNamespace(get_roles=lambda: ["System Manager"], throw=nem, conf=conf)}
        exec(compile(ast.Module(body=[ham], type_ignores=[]), "<cua>", "exec"), ns)
        try:
            ns["_chan"]()
            bi_chan = False
        except Chan as e:
            bi_chan = True
            dung("câu chặn nói rõ site thử", "site thử" in str(e))
        la("conf %r bị chặn" % conf, bi_chan, mong_chan)


@ca("#793 khung: ca ghi Cài đặt mà điểm lưu không lùi được thì ca đỏ, lượt không sạch, ghi rõ Cài đặt nào")
def _cai_dat_ro_ri():
    for ro_ri in (False, True):
        f, n = _nap(ro_ri)

        def ghi():
            f.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", (CD, "email_phong_nhan_su", "gia@example.com"))
        n["CA"].append(("ghi cài đặt", ghi))
        k = n["chay_het"](im=0)
        la("rò rỉ=%s: sạch" % ro_ri, k["sach"], 0 if ro_ri else 1)
        la("rò rỉ=%s: số ca đỏ" % ro_ri, k["hong"], 1 if ro_ri else 0)
        la("rò rỉ=%s: ghi đúng Cài đặt lệch" % ro_ri, k["cai_dat_lech"], [{"ca": "ghi cài đặt", "cai_dat": [CD]}] if ro_ri else [])
        dung("rò rỉ=%s: dọn bộ đệm Cài đặt đã ghi" % ro_ri, CD in f.don_cache)


def _ham_ghi(f, doc):
    def ham():
        f.db.sql("delete from `tabSingles` where doctype=%s", (CD,))
        f.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", (CD, "email_phong_nhan_su", "gia@example.com"))
        doc.append(f.db.sql("select field, value from `tabSingles` where doctype=%s", (CD,)))
    return ham


@ca("bench vắt qua nửa đêm: ca hỏng vì sang ngày mới được chạy lại trọn một lần và vẫn phải đạt; không đổi ngày thì đỏ là đỏ")
def _qua_nua_dem():
    def chay(ngay, dat_lan, ro_ri=False):
        """ngay: ngày đọc được lần lượt; dat_lan: lượt thứ mấy của ca thì đạt."""
        f, n = _nap(ro_ri)
        con, lan = list(ngay), []

        def ham():
            lan.append(1)
            f.db.sql("insert into `tabSingles` (doctype, field, value) values (%s, %s, %s)", (CD, "o", "gia"))
            n["dung"]("phép so của ca", len(lan) == dat_lan)
        n["CA"].append(("ca đêm", ham))
        with patch.dict(n, nowdate=lambda: con.pop(0) if len(con) > 1 else con[0]):
            k = n["chay_het"](im=0)
        return len(lan), k["dat"], k["hong"], k["sach"], len(k["qua_nua_dem"])
    a, b = "2026-12-28", "2026-12-29"
    la("đổi ngày giữa ca, lượt lại đạt", chay([a, b], 2), (2, 1, 0, 1, 1))
    la("lượt lại vẫn hỏng thì đỏ, không thử tiếp", chay([a, b], 3), (2, 0, 1, 1, 1))
    la("không đổi ngày thì đỏ ngay", chay([a, a], 2), (1, 0, 1, 1, 0))
    la("đạt lúc đổi ngày thì không chạy lại", chay([a, b], 1), (1, 1, 0, 1, 0))
    # Codex #1173: lượt đầu làm sót dữ liệu ngoài điểm lưu rồi đỏ, lượt sau dọn mất dấu và đạt. Không được chạy lượt sau.
    def sot(ghi, xoa):
        f, n = _nap(True)
        con, lan = [a, b], []

        def ham():
            lan.append(1)
            (ghi if len(lan) == 1 else xoa)(f, n)
            n["dung"]("phép so của ca", len(lan) == 2)
        n["CA"].append(("ca sót", ham))
        with patch.dict(n, nowdate=lambda: con.pop(0) if len(con) > 1 else con[0]):
            k = n["chay_het"](im=0)
        return len(lan), k["dat"], k["hong"], k["sach"], len(k["qua_nua_dem"])
    la("lượt đầu để sót Cài đặt thì đỏ luôn, không chạy lại", sot(
        lambda f, n: f.db.singles.update({(CD, "sot"): "1"}), lambda f, n: f.db.singles.pop((CD, "sot"))), (1, 0, 1, 0, 0))

    def moi_moc(f):
        return [f.db.du_lieu] + list(f.db.moc.values())
    for ten, loai, ghi_so in (("đếm được", None, False), ("ca đã ghi vào sổ dọn", "ToDo", True)):
        def ghi(f, n):
            khoa = (loai or n["DEM_CANH"][0], "sot")
            [m.update({khoa: 1}) for m in moi_moc(f)]
            if ghi_so:
                n["_DA_TAO"].append(khoa)

        def xoa(f, n):
            [m.pop((loai or n["DEM_CANH"][0], "sot"), None) for m in moi_moc(f)]
        la("lượt đầu để sót chứng từ (%s) thì đỏ luôn, không chạy lại" % ten, sot(ghi, xoa), (1, 0, 1, 0, 0))
    f, n = _nap()
    f.local.new_doc_templates = ngoai = {"Phiếu": a}
    thay = []
    for _ in range(2):
        n["CA"].append(("ca tạo phiếu", lambda: thay.append(f.local.new_doc_templates.setdefault("Phiếu", b))))
    n["chay_het"](im=0)
    la("mỗi ca bắt đầu với bộ mẫu bản ghi trống, không giữ ngày của ca trước", thay, [b, b])
    dung("sau ca trả lại bộ mẫu của phiên", f.local.new_doc_templates is ngoai and ngoai == {"Phiếu": a})
    la("mất điểm lưu thì không chạy lại", clt.hong_vi_doi_ngay(["x"], True, a, b), False)


@ca("#793 singles_rieng: đọc, ghi Cài đặt đi sang tên giả; dòng thật giữ nguyên; bộ đệm dọn trước và sau")
def _singles_rieng():
    f, n = _nap()
    that_truoc = dict(f.db.singles)
    doc = []
    ham = _ham_ghi(f, doc)
    n["CA"].append(("ca riêng", n["_boc_rieng"](ham, (CD,))))
    k = n["chay_het"](im=0)
    la("ca riêng đạt", (k["dat"], k["hong"]), (1, 0))
    la("ca chỉ thấy giá trị giả của chính nó", doc, [[("email_phong_nhan_su", "gia@example.com")]])
    la("dòng thật giữ nguyên", f.db.singles, that_truoc)
    dung("ca không gửi tên Cài đặt thật vào câu tabSingles nào", not any(
        "tabsingles" in q.lower() and not q.lower().startswith("select doctype, field, value") and CD in (v or ())
        for q, v in f.db.cau if "where doctype=%s" in q or q.lower().startswith(("insert", "delete"))))
    dung("dọn bộ đệm Cài đặt", f.don_cache.count(CD) >= 2)
    # Đột biến tại chỗ: bỏ lớp đổi tên thì phép chốt trong ca phải đỏ.
    f2, n2 = c243._nap((TEP.read_text()).replace("q, v2 = clt.doi_singles(query, v, ban_do)", "q, v2 = query, v"))
    f2.db = CSDLCaiDat()
    f2.get_all = lambda *a, **k: [CD]
    f2.clear_cache = lambda doctype=None: None
    n2["CA"].append(("ca riêng hỏng", n2["_boc_rieng"](_ham_ghi(f2, []), (CD,))))
    k2 = n2["chay_het"](im=0)
    dung("bỏ đổi tên thì phép chốt bắt được", k2["hong"] == 1 and "Cài đặt thật giữ nguyên" in str(k2["ket_qua"]))


@ca("#793 phép đổi tên Cài đặt: tham số tuple, dict, chữ viết thẳng; câu không chạm tabSingles giữ nguyên")
def _doi_ten():
    bd = {CD: clt.ten_gia(CD)}
    g = clt.ten_gia(CD)
    la("tuple", clt.doi_singles("select value from `tabSingles` where doctype=%s and field=%s", (CD, "x"), bd)[1], (g, "x"))
    la("dict qb", clt.doi_singles("select `value` from `tabSingles` where `doctype`=%(param1)s", {"param1": CD}, bd)[1], {"param1": g})
    la("chữ viết thẳng", clt.doi_singles("select value from tabSingles where doctype='%s'" % CD, (), bd)[0],
       "select value from tabSingles where doctype='%s'" % g)
    la("câu khác giữ nguyên", clt.doi_singles("select name from `tabUser` where name=%s", (CD,), bd), ("select name from `tabUser` where name=%s", (CD,)))
    la("ghi nhận diện", clt.singles_bi_ghi("/* x */ DELETE from `tabSingles` where doctype=%s", (CD,), {CD, "Khac"}), {CD})
    la("đọc không phải ghi", clt.singles_bi_ghi("select * from `tabSingles` where doctype=%s", (CD,), {CD}), set())
    la("lệch theo doctype", clt.singles_lech([(CD, "a", "1"), ("B", "x", None)], [(CD, "a", "2"), ("B", "x", "")]), [CD])
    dung("tên giả khác tên thật", g != CD and g not in (CD,))


@ca("#793 khung: trong ca tác vụ nền chỉ ghi lại, gọi ra ngoài bị chặn, thư câm, kể cả khi ca nổ; sau ca trả nguyên")
def _chan_ra_ngoai():
    ra = []

    class Session:
        def request(self, method, url, *a, **k):
            ra.append(url)
            return "ok"
    rs = ModuleType("requests.sessions")
    rs.Session = Session
    rq = ModuleType("requests")
    rq.sessions = rs
    # rq giả: Queue.enqueue_call là lớp cuối trước Redis, nơi khung chặn tác vụ nền.
    day_redis = []

    class Queue:
        def enqueue_call(self, func=None, *a, **k):
            day_redis.append(func)
            return "job-that"
    rqm = ModuleType("rq")
    rqm.Queue = Queue
    with patch.dict(sys.modules, {"requests": rq, "requests.sessions": rs, "rq": rqm}):
        f, n = _nap()
        f.flags.mute_emails = "cũ"
        trong = {}

        def ca_no():
            trong["mute"] = f.flags.mute_emails
            job = Queue().enqueue_call(func="frappe.utils.background_jobs.execute_job", job_id="vgb-gui-tin",
                kwargs={"method": "vagabond.gui_tin", "tin": "x"})
            la("trả job giả mang đúng job_id (logic Frappe phía trên vẫn chạy)", (job.id, job.get_status()), ("vgb-gui-tin", "queued"))
            # Ca tự giả lập Redis hỏng (như HĐĐT #266) vẫn đè được lớp chặn của khung.
            with patch.object(Queue, "enqueue_call", side_effect=RuntimeError("redis hỏng giả")):
                try:
                    Queue().enqueue_call(func="x")
                    dung("patch của ca phải đè lớp chặn", False)
                except RuntimeError:
                    pass
            la("gọi nội bộ vẫn được", Session().request("GET", "http://127.0.0.1:8000/api"), "ok")
            try:
                Session().request("POST", "https://openapi.zalo.me/v3/oa/message?access_token=bi-mat")
                dung("gọi ra ngoài phải bị chặn", False)
            except RuntimeError:
                pass
            raise ValueError("nổ giữa chừng")
        n["CA"].append(("ca nổ", ca_no))
        k = n["chay_het"](im=0)
        la("thư câm trong ca", trong["mute"], True)
        la("tác vụ nền không vào Redis", day_redis, [])
        la("đếm tác vụ đã chặn", k["da_chan"]["tac_vu"], 1)
        la("ghi lời gọi bị chặn, không lộ token", k["da_chan"]["goi_ra_ngoai"], ["POST https://openapi.zalo.me/v3/oa/message"])
        la("chỉ lời gọi nội bộ đi qua", ra, ["http://127.0.0.1:8000/api"])
        la("ca nổ vẫn đỏ", k["hong"], 1)
        la("cờ thư trả nguyên", f.flags.mute_emails, "cũ")
        la("enqueue_call trả về hàm gốc", (Queue().enqueue_call(func="a"), day_redis), ("job-that", ["a"]))
        la("Session.request trả về gốc", Session().request("GET", "https://vi.du"), "ok")


@ca("PR 1125: ca kết nối riêng chạy trước dù đăng ký sau, ca khác giữ nguyên thứ tự")
def _ket_noi_rieng_truoc():
    f, n = _nap()
    chay = []

    def tao(ten, mo_dun):
        def ham():
            chay.append(ten)
        ham.__module__ = "vagabond.khung.kiem_that." + mo_dun
        return (ten, ham)
    n["CA"].extend([tao("a", "thu_a"), tao("b", "thu_b"), tao("rieng", "thu_quyen_hieu_luc"), tao("c", "thu_c")])
    n["chay_het"]()
    la("thứ tự chạy thật", chay, ["rieng", "a", "b", "c"])
    # Tên trong hằng phải là mô đun có thật và đã đăng ký ở cửa chạy.
    cua = (TEP.parent / "cua.py").read_text(encoding="utf-8")
    for m in clt.MO_DUN_KET_NOI_RIENG:
        dung("mô đun có thật", (TEP.parent / (m + ".py")).exists())
        dung("đã đăng ký", "import " + m in cua)
