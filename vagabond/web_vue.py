"""Dữ liệu trang Vue dùng nguyên cửa công khai hiện có, không đọc bản nháp."""
import re
from html.parser import HTMLParser
from vagabond import noi_dung_web, trang_khach


class CayChinhSach(HTMLParser):
    """HTML đã sanitize -> cây thẻ cho Vue h(), không biên dịch nội dung thành template."""
    THE = frozenset(('p', 'br', 'strong', 'em', 'b', 'i', 'u', 's', 'h1', 'h2', 'h3', 'h4', 'h5', 'h6', 'ul', 'ol', 'li', 'a', 'blockquote', 'pre', 'code', 'hr', 'table', 'thead', 'tbody', 'tr', 'th', 'td'))

    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.goc = []
        self.ngan = [self.goc]
        self.the = []

    def handle_starttag(self, tag, attrs):
        if tag not in self.THE:
            return
        a = dict(attrs)
        props = {}
        if tag == 'a':
            href = trang_khach._lien_ket_an_toan(a.get('href'))
            if href:
                props['href'] = href
                props['rel'] = 'noopener noreferrer'
        n = {'tag': tag, 'props': props, 'con': []}
        self.ngan[-1].append(n)
        if tag not in ('br', 'hr'):
            self.ngan.append(n['con'])
            self.the.append(tag)

    def handle_endtag(self, tag):
        if tag in self.the:
            i = len(self.the) - 1 - self.the[::-1].index(tag)
            self.the = self.the[:i]
            self.ngan = self.ngan[:i + 1]

    def handle_data(self, data):
        self.ngan[-1].append(data)


def chinh_sach_vue(ds, duong=None):
    """THUẦN (Codex #484): chính sách ở chân trang Vue giữ trong /web_moi, không
    nhảy sang trang cũ. Cùng luật lọc với trang đặt bánh Vue: chỉ /chu-thuong.

    v603: trang Vue đang phát ở đường công khai (biên nhận /banh/xong khi đã
    tráo) thì trỏ thẳng ba trang chính sách công khai, không lọt về /web_moi."""
    tien_to = '' if duong is not None and trang_chu_dat_banh(duong) == '/' else '/web_moi'
    return [dict(c, duong=tien_to + c['duong']) for c in ds or []
            if re.fullmatch(r'/[a-z-]+', str(c.get('duong') or ''))]


def nut_lien_he_bien_nhan(lh, nhan):
    """THUẦN (Codex #484): nút Zalo, Messenger của biên nhận Vue lấy chữ từ sổ
    nhãn đã xuất bản (Marketing sửa trong Editor), trống thì chữ mặc định."""
    ra = []
    for kenh, khoa, mac_dinh in trang_khach.NUT_LIEN_HE_BIEN_NHAN:
        u = trang_khach._lien_ket_an_toan((lh or {}).get(kenh))
        if u:
            chu = (nhan or {}).get(khoa)
            ra.append({'href': u, 'khoa': khoa, 'ten': chu.strip() if isinstance(chu, str) and chu.strip() else mac_dinh})
    # Cùng nút "Gọi" như biên nhận trang cũ (trang cũ cũng không có khoá nhãn cho nút này).
    so = str((lh or {}).get('dien_thoai_so') or '')
    if so and re.fullmatch(r'\+?[0-9]{6,15}', so):
        ra.append({'href': 'tel:' + so, 'khoa': '', 'ten': 'Gọi ' + str((lh or {}).get('dien_thoai') or so), 'lop': 'phu'})
    return ra


def bang_bien_nhan():
    """THUẦN (Codex #484): bảng câu nghiệp vụ -> nhãn cho biên nhận Vue, lấy từ
    đúng một nguồn với biên nhận trang cũ."""
    tien_to, khoa, mac_dinh = trang_khach.TIEN_TO_TU_LAY
    return {'gia_tri': {k: list(v) for k, v in trang_khach.GIA_TRI_BIEN_NHAN.items()},
            'tien_to': [tien_to, khoa, mac_dinh]}


def doi_ngon_ngu_html(duong, ngon_ngu, co_en, nhan):
    """THUẦN (Codex #484): link đổi ngôn ngữ trang chính sách Vue, chữ đọc từ nhãn
    ngon_ngu_vn / ngon_ngu_en như trang chính sách cũ."""
    nhan = nhan or {}
    chu = lambda k, d: (nhan.get(k).strip() if isinstance(nhan.get(k), str) and nhan.get(k).strip() else d)
    if ngon_ngu == 'en':
        return '<a href="%s">%s</a>' % (trang_khach._e(duong), trang_khach._e(chu('ngon_ngu_vn', 'Tiếng Việt')))
    if co_en:
        return '<a href="%s?ngon_ngu=en">%s</a>' % (trang_khach._e(duong), trang_khach._e(chu('ngon_ngu_en', 'English')))
    return ''


def cay_chinh_sach(html):
    p = CayChinhSach()
    p.feed(html or '')
    return p.goc


# v605 (anh Việt 18/10/2026, SEO trang đặt bánh trên tên miền chính).
# Trước đây mô tả và ảnh xem trước lấy từ khối Editor đầu tiên có ảnh, mà khối
# đó là "Mở các kênh đặt hàng" kèm logo Grab: Google và Facebook hiện đúng câu
# đó và logo Grab. Nay dùng mô tả, ảnh cố định của riêng tiệm. Chưa mở cho Editor
# sửa (Codex #491: nhãn chưa đăng ký trong noi_dung_web.NHAN thì Editor không lưu
# được); muốn mở thì đăng ký nhãn và kiểm qua đường lưu thật của Editor.
SEO_MO_TA = ("The Vagabond Pâtisserie, tiệm bánh ngọt Pháp tại 9 Trần Cao Vân, trung tâm TP.HCM. "
	"Đặt bánh sinh nhật, entremet và bánh theo mùa online, nhận tại The Vagabond hoặc giao tận nơi.")
SEO_ANH = "/assets/vagabond/web_order/og-banh.jpg"
TEN_TIEM = "The Vagabond Pâtisserie"
DIEN_THOAI = "+84931224334"


def gio_mo_cua_ld(chu):
    """THUẦN (v728): "7:00 - 22:00" (ô giờ mở cửa của cửa hàng ở Biên tập web) thành "Mo-Su 07:00-22:00"
    cho dữ liệu thông tin tiệm. Chữ dạng khác (nhiều khung, ghi chú) thì trả "" và không đưa lên."""
    import re
    m = re.fullmatch(r"\s*(\d{1,2})(?:[:hg](\d{2})?)?\s*-\s*(\d{1,2})(?:[:hg](\d{2})?)?\s*", str(chu or ""))
    if not m:
        return ""
    a, b = int(m.group(1)), int(m.group(3))
    if not (0 <= a < b <= 24):
        return ""
    return "Mo-Su %02d:%s-%02d:%s" % (a, m.group(2) or "00", b, m.group(4) or "00")


def mang_xa_hoi_ld(nd):
    """THUẦN (v728): link Facebook, Instagram, TikTok ở thẻ Liên hệ và link chỉ đường (Google Maps) của
    cửa hàng đang hiện, cho ô sameAs của thông tin tiệm. Chỉ nhận link https."""
    import re
    nd = nd or {}
    lh = nd.get('lien_he') or {}
    ds = [lh.get(k) for k in ('facebook', 'instagram', 'tiktok')]
    ds += [c.get('chi_duong') for c in ((nd.get('thong_tin') or {}).get('cua_hang') or []) if c and c.get('hien') and c.get('loai') != 'bep']
    ra = []
    for u in ds:
        u = str(u or '').strip()
        if re.match(r"^https://[^\s/@\\]+(/|$)", u) and not re.search(r"\s", u) and u not in ra:
            ra.append(u)
    return ra


def du_lieu_cau_truc(goc, anh, them=(), nd=None):
    """THUẦN: khối JSON-LD cho Google (tên tiệm, địa chỉ, điện thoại, logo).

    them: các khối thêm của riêng trang (06/12/2026: ItemList bánh theo mùa của /in-season).
    Trả chuỗi đã chặn "</" để nhúng thẳng vào thẻ script mà không đóng thẻ sớm."""
    import json
    d = [{
        "@context": "https://schema.org", "@type": "Bakery", "name": TEN_TIEM,
        "url": goc + "/", "image": anh, "logo": goc + "/assets/vagabond/pwa/icon-512.png",
        "telephone": DIEN_THOAI, "priceRange": "$$", "servesCuisine": "French pastry",
        "address": {"@type": "PostalAddress", "streetAddress": "9 Trần Cao Vân",
            "addressLocality": "Phường Sài Gòn", "addressRegion": "TP. Hồ Chí Minh", "addressCountry": "VN"},
        "hasMenu": goc + "/",
    }, {"@context": "https://schema.org", "@type": "WebSite", "name": TEN_TIEM, "url": goc + "/"}]
    # v728: mạng xã hội, chỉ đường (sameAs) và giờ mở cửa lấy từ thẻ Liên hệ, thẻ Cửa hàng ở Biên tập web.
    if nd:
        cung = mang_xa_hoi_ld(nd)
        if cung:
            d[0]["sameAs"] = cung
        gio = next((gio_mo_cua_ld(c.get('gio_mo_cua')) for c in ((nd.get('thong_tin') or {}).get('cua_hang') or [])
            if c and c.get('hien') and c.get('loai') != 'bep' and gio_mo_cua_ld(c.get('gio_mo_cua'))), "")
        if gio:
            d[0]["openingHours"] = gio
    d += [x for x in them or () if x]
    return json.dumps(d, ensure_ascii=False).replace("</", "<\\/")


def seo_banh(mien="order.thevagabondpatisserie.com", duong="/"):
    nd = noi_dung_web.cong_khai()
    nhan = nd.get('nhan') or {}
    goc = 'https://' + mien
    # v692: canonical là đường sạch của đúng màn; "/" và "/banh" cũ là trang chủ "/".
    d = "/".join(x for x in str(duong or "").split("/") if x)
    d = "/" if d in ("", "banh") else "/" + d
    anh = goc + SEO_ANH
    mo_ta, tieu_de = SEO_MO_TA[:300], nhan.get('dat_banh_e7c59d5a1') or 'Đặt bánh · The Vagabond Pâtisserie'
    # v715 (anh Việt 04/12/2026): trang chủ, đặt trước, ưu đãi, tuyển dụng có tiêu đề và mô tả
    # riêng trên Google (trước dùng chung một câu). Chữ nằm trong sổ nhãn của Biên tập web
    # (noi_dung_web.NHAN, khoá seo_td_*, seo_mt_*), Marketing sửa được; ô trống thì dùng câu mặc định.
    khoa_seo = {'/': 'trang_chu', '/banh-co-san-hom-nay': 'hom_nay', '/dat-truoc': 'dat_truoc', '/uu-dai': 'uu_dai', '/tuyen-dung': 'tuyen_dung'}.get(d)
    mac = getattr(noi_dung_web, 'NHAN', None) or {}
    def _chu_seo(k):
        v = nhan.get(k)
        return v.strip() if isinstance(v, str) and v.strip() else ((mac.get(k) or {}).get('mac_dinh') or '')
    # v1017 (anh Việt 24/12/2026): link chia sẻ của mục nào thì thẻ xem trước mang tên mục đó, trước ghi chung
    # "Đặt bánh". Cùng câu với trang khi đổi màn (the-trang.js, loại "muc").
    ten_muc = _chu_seo({'in-store': 'mm_giao_banh_tai_tiem', 'thiet-ke-rieng': 'tab_thiet_ke_rieng', 've-su-kien': 'tab_ve_su_kien',
        'tiec': 'tab_ve_su_kien', 'dac-biet-tuan-nay': 'tab_dac_biet'}.get(d.split('/')[1], ''))
    if ten_muc:
        tieu_de = ten_muc + ' · ' + TEN_TIEM
    if khoa_seo:
        tieu_de = _chu_seo('seo_td_' + khoa_seo) or tieu_de
        mo_ta = _chu_seo('seo_mt_' + khoa_seo) or mo_ta
    # v712 (anh Việt 03/12/2026, Bing Webmaster báo ba trang thiếu H1): dòng H1 in sẵn
    # trong HTML máy chủ trả về. Trang dựng bằng JS nên máy không chạy JS trước giờ
    # không thấy H1 nào; khi JS chạy, tiêu đề của chính màn đó thay vào, giao diện không đổi.
    h1 = {'/': 'The Vagabond Pâtisserie, tiệm bánh ngọt thủ công tại Sài Gòn',
          '/banh-co-san-hom-nay': 'Bánh có sẵn hôm nay tại The Vagabond Pâtisserie',
          '/dat-truoc': 'Đặt bánh trước tại The Vagabond Pâtisserie',
          '/uu-dai': 'Ưu đãi tại The Vagabond Pâtisserie',
          '/tuyen-dung': 'Tuyển dụng tại The Vagabond Pâtisserie'}.get(d, '')
    # v708 (anh Việt 02/12/2026): trang /in-season mang tiêu đề, mô tả của mùa đang
    # chạy (hai ô ở Mùa vụ), để Google hiện đúng "Bánh Giáng sinh..." thay cho "Đặt bánh".
    if d == '/in-season' or d.startswith('/in-season/'):
        from vagabond import mua_vu_web
        s = mua_vu_web.seo_trang_mua()
        tieu_de, mo_ta = s.get('title') or tieu_de, s.get('description') or mo_ta
        h1 = s.get('h1') or ''
    # 06/12/2026: trang /in-season có thêm khối ItemList trỏ trang /mon của từng bánh,
    # để Google nối trang mùa với trang bánh. Đọc hỏng thì trang chạy như cũ.
    them_ld = []
    if d == '/in-season':
        try:
            from vagabond import google_merchant as gm
            them_ld.append(gm.ds_mua_ld(gm.mon_dua_google(), goc))
        except Exception:
            them_ld = []
    # v714, v715 (anh Việt 04/12/2026): in sẵn nội dung màn đang mở (bánh, giá, ảnh, link,
    # ưu đãi, vị trí tuyển) cho máy không chạy JS. Chỉ khi công tắc ở Cài đặt bật và màn
    # đó có bản in sẵn; rỗng thì trang chạy như cũ. Nạp ngay tại đây vì các ca cũ nạp
    # riêng hàm này.
    in_san = ''
    try:
        from vagabond import in_san_web
        in_san = in_san_web.trang(d) or ''
    except Exception:
        in_san = ''
    # Trang một bánh của mùa (/in-season/<mã hoặc khoá thẻ>): tiêu đề, mô tả riêng
    # của bánh đó và canonical về trang /mon/<mã>, để Google không coi các trang
    # này là trùng nhau. Không tìm ra bánh thì giữ chữ của mùa và đường của chính trang.
    url = goc + d
    if d.startswith('/in-season/'):
        try:
            from urllib.parse import unquote
            from vagabond import google_merchant as gm
            m = gm.tim_theo_duong(gm.mon_dua_google(), unquote(d.split('/')[2]))
        except Exception:
            m = None
        if m:
            tieu_de, mo_ta, anh, url = gm.tieu_de_trang(m), gm.mo_ta_trang(m), m.get('anh') or anh, gm.duong_cua(m, goc)
            h1 = m.get('ten') or h1
            # 28/12/2026: trang một bánh theo mùa có dữ liệu Product như trang /mon.
            them_ld.append(gm.product_ld(m, goc))
            # v728 (anh Việt 07/12/2026, Semrush báo trùng title với trang /mon của cùng bánh): trang
            # /in-season/<bánh> mang title "Đặt <tên bánh> <tên mùa>" và mô tả mở bằng câu đó; canonical
            # vẫn về /mon. Câu mẫu Marketing sửa ở Biên tập web (nhóm Google).
            try:
                from vagabond import in_san_web as _isw, mua_vu
                ten_mua = (mua_vu.hang_theo_mua() or {}).get('ten_mua') or ''
                if ten_mua:
                    rieng = _isw.seo_mua_banh(gm.chu_google(m.get('ten')), ten_mua, gm.chu_gia(m.get('gia') or 0), mo_ta, nhan)
                    tieu_de, mo_ta = rieng['title'], rieng['description']
            except Exception:
                pass
    # v728: trang một bánh (/banh/<bánh>), một ưu đãi, một vị trí tuyển có title, mô tả, H1 riêng;
    # trang bánh có thêm dữ liệu Product. Không tìm ra thì giữ title chung như trước.
    if d.count('/') == 2 and d.split('/')[1] in ('banh', 'uu-dai', 'tuyen-dung'):
        try:
            from vagabond import in_san_web as _isw
            ct = _isw.seo_trang(d)
        except Exception:
            ct = None
        if ct:
            tieu_de, mo_ta, h1 = ct.get('title') or tieu_de, ct.get('description') or mo_ta, ct.get('h1') or ''
            if ct.get('image'):
                anh = ct['image'] if str(ct['image']).startswith('http') else goc + ct['image']
            if ct.get('product'):
                sp = dict(ct['product'])
                sp['offers'] = dict(sp['offers'], url=url)
                sp['image'] = [u if str(u).startswith('http') else goc + u for u in sp.get('image') or []]
                them_ld.append(sp)
    # Thẻ H1 in sẵn vào trong #app: ẩn khỏi mắt kiểu máy đọc màn hình vẫn đọc được
    # (không display:none) để lúc đang tải không loé chữ lạ; Vue dựng xong thì tiêu
    # đề của chính màn đó thay vào. Dựng ngay tại đây vì các ca cũ nạp riêng hàm này.
    import html as _html
    h1 = " ".join(str(h1 or "").split())
    h1_html = ('<h1 style="position:absolute;width:1px;height:1px;margin:-1px;padding:0;overflow:hidden;'
               'clip:rect(0 0 0 0);clip-path:inset(50%);white-space:nowrap;border:0">' + _html.escape(h1) + '</h1>') if h1 else ''
    return {'description': mo_ta,
            'image': anh,
            'title': tieu_de,
            'h1': h1,
            # Đã in sẵn cả màn thì tên mùa khách thấy chính là H1, không in thêm H1 ẩn.
            'h1_html': in_san or h1_html,
            'in_san': 1 if in_san else 0,
            'url': url,
            # v1017: /banh-co-san-hom-nay là link gửi khách, nội dung trùng trang chủ: không đưa lên Google để khỏi tranh hạng với "/".
            'khong_tim': 1 if d == '/banh-co-san-hom-nay' else 0,
            'ld_json': du_lieu_cau_truc(goc, goc + SEO_ANH, them_ld, nd)}


# ------------------------------------------------------------ tráo /banh sang bản Vue
# Anh Việt 17/10/2026: chuyển trang đặt bánh sang bản Vue. Công tắc nằm ở Cài đặt
# (Vagabond Settings > Web & quảng cáo > "Dùng trang đặt bánh bản mới"), tắt là
# về trang cũ ngay, không cần deploy. Phần chạm Frappe ở vagabond/trang_banh_vue.py.

# Đường khách -> tệp Vue phát thay khi công tắc bật. Ba trang chính sách cố ý
# KHÔNG tráo: trang cũ dựng chữ ngay trên máy chủ, bộ kiểm của Meta và máy tìm
# kiếm đọc được không cần chạy JS; bản Vue dựng chữ bằng JS.
TEP_VUE = {"banh": "web_moi/banh", "banh/xong": "web_moi/xong"}


def tep_ban_vue(duong, bat, tham_so=None):
    """THUẦN: trả tệp Vue phát thay cho đường này, hoặc "" để giữ trang cũ.

    Nhận /banh (kể cả trang chủ tên miền order, Frappe đã đổi thành "banh"
    trước khi tới đây) và biên nhận /banh/xong[/<token>] (luật định tuyến đã
    đổi thành "banh/xong" và đặt token vào form_dict). v603: Editor xem trước
    (?bien_tap=1) đi theo công tắc, để Marketing xem đúng bản khách đang thấy.
    ?ban=cu luôn mở trang cũ, để nhân viên so hai bản.
    """
    tep = TEP_VUE.get(str(duong or "").strip("/"), "")
    if not tep:
        return ""
    try:
        bat = int(bat or 0)
    except (TypeError, ValueError):
        bat = 0
    if not bat:
        return ""
    q = tham_so or {}
    if str(q.get("ban") or "").strip().lower() == "cu":
        return ""
    return tep


def dung_ban_vue(duong, bat, tham_so=None):
    """THUẦN: đường dẫn này có phát trang Vue thay trang cũ không."""
    return bool(tep_ban_vue(duong, bat, tham_so))


def trang_chu_dat_banh(duong):
    """THUẦN: nút "Về trang đặt bánh" của biên nhận, chính sách Vue: đã tráo (đang
    phát ở /banh/...) thì về "/" (v1196 bỏ /banh), còn lại (đường thử /web_moi/...) về /web_moi/banh."""
    d = str(duong or "")
    return "/" if d == "/banh" or d.startswith("/banh/") else "/web_moi/banh"
