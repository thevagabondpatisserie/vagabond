"""Thử từng điều kiện ô và các rào vòng đời, chỉ làm hỏng bản trong RAM/thư mục tạm."""
import copy
import json
import os
from pathlib import Path
import subprocess
import tempfile

from vagabond import danh_ba_o as db

GOC = Path(__file__).resolve().parents[3]


def main():
    mau = json.loads(Path(__file__).with_name('mau_phan_quyen_a_1113.json').read_text())
    rows = mau['rows']

    def expected(r):
        return set(r['keys']) | ({'HNGD'} if r['lon'] else set()) | ({'ATAPP'} if r['app'] else set())

    for r in rows:
        assert set(db.tinh_o(r['vai'], r['context'])) == expected(r), r['ten']
    goc = db.DANH_BA
    bat = []
    try:
        for i, o in enumerate(goc):
            moi = copy.deepcopy(goc)
            moi[i]['dieu_kien'] = ['khong', moi[i]['dieu_kien']]
            db.DANH_BA = moi
            assert any(set(db.tinh_o(r['vai'], r['context'])) != expected(r) for r in rows), o['ma']
            bat.append(o['ma'])
    finally:
        db.DANH_BA = goc
    print('Điều kiện từng ô: %d/%d bị bắt; đã trả về bản gốc.' % (len(bat), len(goc)))
    luat_goc = db.cac_luat
    caught_flags = 0
    try:
        for key, field in [('S.coBrief', 'brief'), ('S.coKeHoach', 'ke_hoach_mkt')]:
            for mode in ('bo_mkt', 'bo_2', 'mo_0'):
                def hong(vai, context):
                    q = luat_goc(vai, context)
                    v = context.get(field)
                    if mode == 'bo_mkt':
                        q[key] = bool(v)
                    elif mode == 'bo_2':
                        q[key] = bool(v) and q['coQuyenMkt']
                    else:
                        q[key] = q[key] or v == 0
                    return q
                db.cac_luat = hong
                assert any(set(db.tinh_o(r['vai'], r['context'])) != expected(r) for r in rows), (key, mode)
                caught_flags += 1
    finally:
        db.cac_luat = luat_goc
    print('Nhánh cờ 0/1/2: %d/6 bị bắt; đã trả về bản gốc.' % caught_flags)
    app = (GOC / 'vagabond/public/js/app_bep.js').read_text()
    healthy = subprocess.run(['node', str(Path(__file__).with_name('gia_lap_trang.js')),
                              '--phan-quyen-a', '--trang-thai'], capture_output=True, text=True, timeout=30)
    assert healthy.returncode == 0, healthy.stderr
    # Mỗi thay thế phải khớp đúng một lần; ca trạng thái chạy nguyên app đã làm hỏng.
    mutants = [
        ('lọc card', "    if (!tcCo(fn)) return '';", ''),
        ('ràng buộc tài khoản', 'TC_QUYEN.user !== u', 'false'),
        ('gọi khi còn mới', 'Date.now() - quyen.luc > TC_QUYEN_GIU_MS', 'true'),
        ('không hỏi khi hết hạn', 'Date.now() - quyen.luc > TC_QUYEN_GIU_MS', 'false'),
        ('gọi trùng nền', 'if (q.dang) return q.dang;', ''),
        ('vẽ lại dù giống nhau', '(!nen || doi)', 'true'),
        ('không áp thu hồi', '(!nen || doi)', '!nen'),
        ('lỗi mạng mất quyền cũ', 'if (!nen && S.user === user', 'if (S.user === user'),
        ('lỗi dữ liệu mất quyền cũ', 'if (!giuCu) tcLoiQuyen();', 'tcLoiQuyen();'),
        ('quay về mất ô', 'var daNap = quyen.trang_thai === \'xong\';', "var daNap = quyen.trang_thai === 'xong'; if (daNap) tcLoiQuyen();"),
        ('nút thử lại khi đang tải', "q.trang_thai !== 'loi' ? ''", "false ? ''"),
        ('nhầm sự kiện bấm thành tải nền', 'function () { return tcThuLaiQuyen(false); }', 'function (e) { return tcThuLaiQuyen(e); }'),
        ('không cập nhật mốc', 'q.luc = Date.now();', 'q.luc = 0;'),
    ]
    caught = []
    with tempfile.TemporaryDirectory() as tmp:
        for name, old, new in mutants:
            count = app.count(old)
            # Hai nhánh success/error của ghim dùng cùng rào, phá cả hai.
            assert count == (2 if name == 'ghim của người cũ' else 1), (name, count)
            p = Path(tmp) / 'app.js'
            p.write_text(app.replace(old, new))
            env = dict(os.environ, NGUON_APP=str(p))
            r = subprocess.run(['node', str(Path(__file__).with_name('gia_lap_trang.js')),
                                '--phan-quyen-a', '--trang-thai'], env=env, capture_output=True, text=True, timeout=30)
            if r.returncode:
                caught.append(name)
            else:
                print('CHƯA BẮT:', name)
    print('Vòng đời JS: %d/%d bị bắt; chỉ sửa bản tạm.' % (len(caught), len(mutants)))
    return 0 if len(caught) == len(mutants) else 1


if __name__ == '__main__':
    raise SystemExit(main())
