"""B1: chỉ tính đề xuất. Không Frappe, không mạng, không suy ra hay ghi vai.

Nguồn luật: docs/nghiep-vu/phan-quyen-theo-bo-phan-27-12-2026.md.
"""
from collections import Counter
from vagabond.danh_ba_o import DANH_BA

# Quyết định 27/12/2026, mục Luật đã chốt. KHÔNG lấy ai_cung_vao của PR A.
# Của tôi gồm Chấm công, Lịch làm và Đăng ký ca để nhân viên mới nhận ca.
AI_CUNG_VAO = frozenset(('NSCC', 'NSLV', 'NSDK', 'DNC', 'Purchase', 'DXMON',
                        'TBI', 'BMH', 'ACC', 'CDTB', 'CDZR', 'HHGT'))
O = {x['ma']: x for x in DANH_BA}
THEO_NGUOI = frozenset(k for k, v in O.items() if v.get('dieu_kien_nguoi'))
MARKETING = frozenset(k for k, v in O.items() if any(p[0] == 'MKT' for p in v['vi_tri']))
TAI_CHINH = frozenset(k for k, v in O.items() if any(p[0] == 'TC' for p in v['vi_tri']))
# B1 chưa có ánh xạ vai. Các dòng chỉ dành giám đốc được giữ khoá thận trọng.
O_GIAM_DOC = TAI_CHINH | frozenset(('HNGD', 'PAY', 'CDLOI', 'PTDON', 'PTCH', 'QLND', 'QLQ'))
VAI_GIAM_DOC = frozenset(('Giám đốc', 'AP Giám đốc', 'Chủ công ty'))
VAI_BAO_VE = VAI_GIAM_DOC | frozenset(('System Manager', 'Administrator'))
CAP = (('nhan_vien', 'Nhân viên'), ('ql_bo_phan', 'Quản lý bộ phận'),
       ('ql_diem', 'Quản lý điểm bán'), ('ql_nhan_su', 'Quản lý nhân sự'))
CAP_K = {k for k, _ in CAP}


def cap_chuan(value):
    return value if value in CAP_K else dict((v, k) for k, v in CAP).get(value, 'nhan_vien')


def phan_cong(nguoi, kiem_nhiem=()):
    """Cấp quản lý của bộ phận chính không lan sang bộ phận kiêm nhiệm."""
    ra = [(nguoi['bo_phan'], cap_chuan(nguoi.get('cap')))] if nguoi.get('bo_phan') else []
    ra += [(x['bo_phan'], cap_chuan(x.get('cap'))) for x in kiem_nhiem
           if x.get('bo_phan') and x['bo_phan'] != nguoi.get('bo_phan')]
    return ra


def tinh_de_xuat(nguoi, dong, kiem_nhiem=(), ngoai_le=()):
    if set(nguoi.get('vai', ())) & VAI_BAO_VE:
        return sorted(nguoi['hien_nay'])
    pc = set(phan_cong(nguoi, kiem_nhiem))
    if not pc:
        return sorted(AI_CUNG_VAO)
    co = {r['ma_o'] for r in dong if (r['bo_phan'], r['cap']) in pc}
    # Ô điều kiện người giữ cửa gốc, bảng và ngoại lệ không được cấp thay.
    rieng = set(nguoi.get('hien_nay', ())) & THEO_NGUOI
    them = {r['ma_o'] for r in ngoai_le if r['cach'] == 'Thêm'} - THEO_NGUOI
    bot = {r['ma_o'] for r in ngoai_le if r['cach'] == 'Bớt'} - THEO_NGUOI
    return sorted(((co | them) - bot - THEO_NGUOI) | AI_CUNG_VAO | rieng)


def chon_goi(nguoi, goi, mac_dinh):
    """Đếm người bật theo gói thật; loại người quản trị, hoà lấy bậc thấp."""
    dem = Counter(k for n in nguoi if not set(n.get('vai', ())) & VAI_BAO_VE
                  and not set(n.get('goi', ())) & {'giamdoc', 'chucongty', 'gdvh'}
                  for k in set(n.get('goi', ())) if k in goi)
    return min(dem, key=lambda k: (-dem[k], goi[k]['bac'], list(goi).index(k))) if dem else mac_dinh


def soan(nguoi, cac_bp, goi, mac_dinh, o_goi, cu=(), nhom_da_sua=()):
    """Chỉ sinh dòng đề xuất; nhóm người đã sửa (kể cả bỏ hết) giữ nguyên."""
    giu = {tuple(x) for x in nhom_da_sua}
    ra = [dict(r) for r in cu if (r['bo_phan'], r['cap']) in giu]
    for bp in cac_bp:
        for cap, _ in CAP:
            if (bp, cap) in giu:
                continue
            mau = [n for n in nguoi if (bp, cap) in phan_cong(n, n.get('kiem_nhiem', ()))]
            k = chon_goi(mau, goi, mac_dinh.get(bp, ''))
            for ma in sorted(set(o_goi.get(k, ())) - AI_CUNG_VAO - THEO_NGUOI):
                ra.append({'bo_phan': bp, 'cap': cap, 'ma_o': ma})
    return ra


def giu_hien_nay(nguoi, dong):
    if set(nguoi.get('vai', ())) & VAI_BAO_VE or not nguoi.get('bo_phan'):
        return []
    du = set(nguoi['hien_nay']) - set(tinh_de_xuat(nguoi, dong, nguoi.get('kiem_nhiem', ())))
    if nguoi.get('sales_quay') or set(nguoi.get('goi', ())) & {'sales', 'quay'}:
        du -= MARKETING
    return [{'ma_o': ma, 'cach': 'Thêm', 'ly_do': 'Giữ như hiện nay', 'may_soan': 1, 'cho_xem': 1}
            for ma in sorted(du - THEO_NGUOI - AI_CUNG_VAO)]


def xem_truoc(nguoi, dong, kiem_nhiem=(), ngoai_le=()):
    moi = set(tinh_de_xuat(nguoi, dong, kiem_nhiem, ngoai_le))
    cu = set(nguoi['hien_nay'])
    return {'them': sorted(moi - cu), 'bot': sorted(cu - moi),
            'chua_bo_phan': not bool(set(nguoi.get('vai', ())) & VAI_BAO_VE) and not bool(phan_cong(nguoi, kiem_nhiem)),
            'viec': 'Giữ nguyên' if set(nguoi.get('vai', ())) & VAI_BAO_VE else 'Xếp bộ phận' if not phan_cong(nguoi, kiem_nhiem) else '',
            'de_xuat': sorted(moi)}


def kiem_ban(ban_gui, ban_that):
    try:
        dung = str(int(ban_gui)) == str(ban_gui) and int(ban_gui) == int(ban_that)
    except (TypeError, ValueError):
        dung = False
    if not dung:
        raise ValueError('Đề xuất đã được người khác sửa. Xem lại bản mới rồi lưu.')


def kiem_o(ds):
    if not isinstance(ds, list) or any(not isinstance(k, str) or k not in O for k in ds):
        raise ValueError('Ô được chọn không còn trong danh bạ. Tải lại để chọn.')
    if set(ds) & THEO_NGUOI:
        raise ValueError('Ô theo người giữ điều kiện hiện tại, không chọn trong bảng bộ phận.')
    if set(ds) & AI_CUNG_VAO:
        raise ValueError('Ô ai cũng vào luôn được giữ, không cần chọn hoặc đặt ngoại lệ.')
    return sorted(set(ds))
