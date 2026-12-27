/* DOM gia, du dung de CHAY THAT chuoi bam tren man hinh app bep.
 *
 * Vi sao co tep nay. Bo kiem thu tang khung viet bang Python va khong co DOM,
 * nen moi ca kiem dinh toi giao dien deu chi do duoc CHUOI trong ma nguon.
 * Do chuoi khong chung minh duoc hanh vi: mot bien khai ra roi khong dung van
 * qua duoc. Codex neu dung diem nay tren PR #207 va doi bang chung hanh vi.
 *
 * Day KHONG phai mot trinh duyet. No chi lam du nhung viec ma man hinh app
 * bep that su dung toi: doc HTML thanh cay, tim theo id va theo thuoc tinh,
 * gan onclick, noi va ban su kien, doc ghi value va innerHTML. Gap thu gi
 * chua lam thi bao thang chu khong lang le tra ve rong.
 */
'use strict';

var VOID = { input: 1, br: 1, img: 1, hr: 1, meta: 1, link: 1 };

function ElementGia(ten) {
  this.tagName = (ten || 'div').toUpperCase();
  this.attrs = {};
  this.children = [];
  this.parentNode = null;
  this.style = {};
  this.value = '';
  this._nghe = {};
  this.onclick = null;
  this._chu = '';
}

/* `el.dataset.abc` đọc và ghi thuộc tính `data-abc`. Màn bếp dùng dataset
   rất nhiều (data-them, data-bo, data-q...) nên DOM giả phải có, không thì
   ca kiểm hỏng ở chỗ không liên quan gì đến việc đang kiểm.

   Thêm 06/09/2026 cho bộ ca kiểm màn tạo lệnh sản xuất (#206). Thêm mới,
   không đổi hành vi cũ của tệp này. */
Object.defineProperty(ElementGia.prototype, 'dataset', {
  get: function () {
    var el = this;
    if (el._dataset) return el._dataset;
    el._dataset = new Proxy({}, {
      get: function (_, k) {
        if (typeof k !== 'string') return undefined;
        var v = el.getAttribute('data-' + k.replace(/[A-Z]/g, function (c) { return '-' + c.toLowerCase(); }));
        return v === null ? undefined : v;
      },
      set: function (_, k, v) {
        el.setAttribute('data-' + String(k).replace(/[A-Z]/g, function (c) { return '-' + c.toLowerCase(); }), v);
        return true;
      },
      has: function (_, k) {
        return el.hasAttribute('data-' + String(k).replace(/[A-Z]/g, function (c) { return '-' + c.toLowerCase(); }));
      },
    });
    return el._dataset;
  },
});

ElementGia.prototype.getAttribute = function (t) {
  return Object.prototype.hasOwnProperty.call(this.attrs, t) ? this.attrs[t] : null;
};
ElementGia.prototype.setAttribute = function (t, v) { this.attrs[t] = String(v); };
ElementGia.prototype.removeAttribute = function (t) { delete this.attrs[t]; };
ElementGia.prototype.hasAttribute = function (t) {
  return Object.prototype.hasOwnProperty.call(this.attrs, t);
};

/* `el.attributes` như trình duyệt: danh sách {name, value}. Bản nháp tự lưu
   (v533, 48-ban-soan-do.js) lấy khoá ô nhập không có id theo thuộc tính
   data- đầu tiên. Thêm mới, không đổi hành vi cũ của tệp này. */
Object.defineProperty(ElementGia.prototype, 'attributes', {
  get: function () {
    var el = this;
    return Object.keys(el.attrs).map(function (t) { return { name: t, value: el.attrs[t] }; });
  },
});

ElementGia.prototype.addEventListener = function (loai, ham) {
  var ds = (this._nghe[loai] = this._nghe[loai] || []);
  /* Như trình duyệt: cùng một hàm nghe cùng một loại chỉ đăng ký MỘT lần.
     Màn Hàng tặng gắn `root.addEventListener('click', dtgBam)` mỗi lần vẽ
     lại; trình duyệt tự bỏ lần trùng, bản giả cũ thì chạy hai lần và làm ca
     kiểm thấy bill mở hai lần (v534). Thêm mới, hàm khác nhau vẫn như cũ. */
  if (ds.indexOf(ham) >= 0) return;
  ds.push(ham);
};
ElementGia.prototype.removeEventListener = function (loai, ham) {
  var ds = this._nghe[loai] || [];
  var i = ds.indexOf(ham);
  if (i >= 0) ds.splice(i, 1);
};

/* Ban su kien. Khong co bat/noi bot that: chay listener cua chinh phan tu,
   roi di nguoc len cha nhu giai doan noi bot. Du cho man nay vi cac cho bat
   su kien deu la ban than o nhap hoac mot khung cha duy nhat. */
ElementGia.prototype.dispatchEvent = function (ev) {
  ev.target = ev.target || this;
  var nut = this;
  while (nut) {
    ev.currentTarget = nut;
    (nut._nghe[ev.type] || []).slice().forEach(function (f) { f.call(nut, ev); });
    /* Gọi cả thuộc tính `on<loại>` chứ không riêng `onclick`. Màn thật gán
       `inp.oninput` cho ô tìm của tấm chọn món; bản cũ chỉ gọi `onclick`
       nên bắn sự kiện input vào ô đó KHÔNG chạy gì, và ca kiểm tưởng là
       tấm chọn không tìm ra hàng. Bắt được ngày 06/09/2026 khi viết ca 26
       của màn lệnh sản xuất. */
    var ho = nut['on' + ev.type];
    if (typeof ho === 'function') ho.call(nut, ev);
    if (ev._dungNoi) break;
    nut = nut.parentNode;
  }
  return !ev._daChan;
};

ElementGia.prototype.click = function () {
  return this.dispatchEvent(suKien('click', {}, this));
};

ElementGia.prototype.closest = function (chon) {
  var nut = this;
  while (nut) {
    if (nut.hasAttribute && hopBoChon(nut, chon)) return nut;
    nut = nut.parentNode;
  }
  return null;
};

/* v700: matches và isConnected như trình duyệt (ca trả tiêu điểm khi màn vẽ lại thay nút cũ). */
ElementGia.prototype.matches = function (chon) { return hopBoChon(this, chon); };
/* Phần tử giả luôn là nút phần tử (nodeType 1), như trình duyệt. */
ElementGia.prototype.nodeType = 1;
ElementGia.prototype.contains = function (n) { while (n) { if (n === this) return true; n = n.parentNode; } return false; };
Object.defineProperty(ElementGia.prototype, 'isConnected', {
  get: function () { var n = this; while (n.parentNode) n = n.parentNode; return n.tagName === 'body' || n.tagName === 'BODY'; }
});

ElementGia.prototype.querySelectorAll = function (chon) {
  var ra = [];
  di(this, function (n) { if (hopBoChon(n, chon)) ra.push(n); });
  return ra;
};

ElementGia.prototype.appendChild = function (con) {
  if (con.parentNode) {
    var i = con.parentNode.children.indexOf(con);
    if (i >= 0) con.parentNode.children.splice(i, 1);
  }
  con.parentNode = this;
  this.children.push(con);
  return con;
};

/* Them 22/09/2026 cho ca thanh bao tren Desk (#352): chen len dau va go ra.
   Them moi, khong doi hanh vi cu cua tep nay. */
Object.defineProperty(ElementGia.prototype, 'firstChild', {
  get: function () { return this.children[0] || null; },
});
ElementGia.prototype.insertBefore = function (con, truoc) {
  if (con.parentNode) con.remove();
  var i = truoc ? this.children.indexOf(truoc) : -1;
  con.parentNode = this;
  if (i < 0) this.children.push(con); else this.children.splice(i, 0, con);
  return con;
};
ElementGia.prototype.removeChild = function (con) { con.remove(); return con; };
ElementGia.prototype.replaceChild = function (moi, cu) { this.insertBefore(moi, cu); cu.remove(); return cu; };

/* Them 07/10/2026 (v586) cho trinh bien tap web theo the va trang khach:
   ma nguon do dung append()/replaceChildren() cua trinh duyet. Chi nhan phan
   tu, gap chuoi thi NEM LOI chu khong lang le bo qua, de ca kiem khong xanh
   oan tren mot cay thieu nut. Them moi, khong doi hanh vi cu. */
ElementGia.prototype.append = function () {
  for (var i = 0; i < arguments.length; i++) {
    var con = arguments[i];
    if (con == null || con === '') continue;
    if (typeof con !== 'object') throw new Error('DOM gia: append() chi nhan phan tu, khong nhan chuoi: ' + con);
    this._html = null;
    this.appendChild(con);
  }
};
ElementGia.prototype.replaceChildren = function () {
  this.children.slice().forEach(function (c) { c.parentNode = null; });
  this.children = [];
  this._chu = '';
  this._html = null;
  this.append.apply(this, arguments);
};

ElementGia.prototype.remove = function () {
  if (!this.parentNode) return;
  var i = this.parentNode.children.indexOf(this);
  if (i >= 0) this.parentNode.children.splice(i, 1);
  this.parentNode = null;
};

/* Không có con trỏ thật, nhưng mã nguồn có gọi focus() nên phải có mặt.
   Ghi lại ô đang được chọn vào `_DANG_FOCUS` để `document.activeElement` trả
   về đúng phần tử: `ve()` của /kiem-banh dựa vào nó để KHÔNG vẽ lại khi
   người dùng đang gõ dở. Chỉ một tài liệu mỗi lượt chạy, đủ cho bộ kiểm. */
var _DANG_FOCUS = null;
ElementGia.prototype.focus = function () { this._daFocus = true; _DANG_FOCUS = this; };
ElementGia.prototype.blur = function () {
  this._daFocus = false;
  if (_DANG_FOCUS === this) _DANG_FOCUS = null;
};
/* Ô nhập thật có select(); mã nguồn gọi ngay sau focus(). */
ElementGia.prototype.select = function () { this._daChon = true; };
ElementGia.prototype.querySelector = function (chon) {
  return this.querySelectorAll(chon)[0] || null;
};

Object.defineProperty(ElementGia.prototype, 'innerHTML', {
  /* v704: configurable để moi_truong_hop.js bọc thêm phần báo thêm, bớt cho bộ theo dõi DOM. */
  configurable: true,
  /* Thẻ dựng từ HTML của cha (không tự gán innerHTML) đọc ra từ các con,
     như trình duyệt thật. Trước v640 trả rỗng nên `cu.innerHTML = moi.innerHTML`
     xoá trắng thanh trạng thái màn Biên tập menu trong DOM giả. */
  get: function () { return trongHTML(this); },
  set: function (v) {
    this._html = String(v == null ? '' : v);
    /* XOÁ CON CŨ TRƯỚC KHI ĐỌC BẢN MỚI. `doc()` đẩy thẻ mới vào thẳng
       `cha.children`, nên nếu không xoá thì lần vẽ lại thứ hai sẽ CHỒNG lên
       lần đầu chứ không thay thế. Màn hồ sơ thanh toán chỉ vẽ một lần nên
       không lộ ra; trang /kiem-banh vẽ lại sau mỗi lần lưu, và chỗ này làm
       ca kiểm đọc phải ô cũ trong khi HTML mới đã đúng. Bắt được ngày
       06/09/2026 khi dựng ca kiểm gõ ô Huỷ. */
    /* v700: con cũ rời trang như trình duyệt (parentNode null, isConnected false). */
    (this.children || []).forEach(function (c) { c.parentNode = null; });
    this.children = [];
    this._chu = '';
    this.children = doc(this._html, this);
  },
});

/* `el.outerHTML`: chuoi HTML cua CHINH the do, ke ca the mo va cac the con.
 *
 * Vi sao can (v565): vgbGomNhom() cua trang chu doc lai cac dong [data-go] ma
 * scrHome de lai bang `el.outerHTML`, roi xep vao nhom. Thieu thuoc tinh nay
 * thi moi o tren trang chu thanh RONG trong DOM gia, va ca kiem se "xanh" tren
 * mot trang chu khong co o nao - dung kieu bo kiem tu che mat loi (bai hoc
 * 06/09/2026). Chi dien them, khong doi hanh vi cu cua tep nay.
 */
function trongHTML(el) {
  if (el._html != null) return el._html;
  var t = el._chu || '';
  el.children.forEach(function (c) { t += c.outerHTML; });
  return t;
}

Object.defineProperty(ElementGia.prototype, 'outerHTML', {
  get: function () {
    var ten = this.tagName.toLowerCase();
    var t = '<' + ten;
    for (var k in this.attrs) {
      t += ' ' + k + '="' + String(this.attrs[k]).replace(/"/g, '&quot;') + '"';
    }
    t += '>';
    if (VOID[ten]) return t;
    return t + trongHTML(this) + '</' + ten + '>';
  },
  /* v992: gán outerHTML thay CHÍNH thẻ này trong trang, như trình duyệt. */
  set: function (v) {
    var cha = this.parentNode;
    if (!cha) return;
    var moi = doc(String(v == null ? '' : v), new ElementGia('div')).slice();
    moi.forEach(function (c) { c.parentNode = cha; });
    cha.children.splice.apply(cha.children, [cha.children.indexOf(this), 1].concat(moi));
    this.parentNode = null;
    for (var n = cha; n; n = n.parentNode) n._html = null;
  },
});

Object.defineProperty(ElementGia.prototype, 'textContent', {
  get: function () {
    var ra = this._chu || '';
    this.children.forEach(function (c) { ra += c.textContent; });
    return ra;
  },
  /* Trang /kiem-banh đặt textContent để bày lỗi và bày dòng cảnh báo. Gần
     giống trình duyệt thật: xoá sạch con rồi đặt chữ. */
  set: function (v) {
    this._html = null;
    this.children = [];
    this._chu = String(v == null ? '' : v);
  },
});

/* `ve()` của /kiem-banh bỏ qua lần vẽ lại khi lưới đã có con và khoá vẽ
   không đổi. Thiếu thuộc tính này thì nó vẽ lại vô điều kiện, tức là ca kiểm
   chạy trên một đường khác với đường thật. */
Object.defineProperty(ElementGia.prototype, 'childElementCount', {
  get: function () { return this.children.length; },
});

/* v587: classList toi thieu, dung chung cho moi ca (truoc day chi ca Nang cao tu bu). */
Object.defineProperty(ElementGia.prototype, 'classList', {
  get: function () {
    var el = this;
    function ds() { return (el.getAttribute('class') || '').split(/\s+/).filter(Boolean); }
    return {
      add: function (c) { var d = ds(); if (d.indexOf(c) < 0) d.push(c); el.setAttribute('class', d.join(' ')); },
      remove: function (c) { el.setAttribute('class', ds().filter(function (x) { return x !== c; }).join(' ')); },
      toggle: function (c, f) { var d = ds(), co = d.indexOf(c) >= 0; if (f === undefined) f = !co; d = d.filter(function (x) { return x !== c; }); if (f) d.push(c); el.setAttribute('class', d.join(' ')); return f; },
      contains: function (c) { return ds().indexOf(c) >= 0; },
    };
  },
  configurable: true,  /* vai ca cu tu dinh nghia lai classList cua rieng ho */
});
Object.defineProperty(ElementGia.prototype, 'className', {
  get: function () { return this.getAttribute('class') || ''; },
  set: function (v) { this.setAttribute('class', v); },
});

/* `el.parentElement`: màn Chi tiết đơn Sales ẩn hiện khung ô mã tham chiếu
   qua parentElement (#456, 08/10/2026). Thêm mới, cùng nghĩa với parentNode. */
Object.defineProperty(ElementGia.prototype, 'parentElement', {
  get: function () { return this.parentNode || null; },
});

Object.defineProperty(ElementGia.prototype, 'id', {
  get: function () { return this.getAttribute('id') || ''; },
  set: function (v) { this.setAttribute('id', v); },
});

function di(nut, ham) {
  nut.children.forEach(function (c) { ham(c); di(c, ham); });
}

function chonThuocTinh(chon) {
  var m = /^\[([a-zA-Z0-9_-]+)\]$/.exec(String(chon).trim());
  return m ? m[1] : null;
}

/* Bộ chọn. Bốn dạng, đủ hết chỗ màn bếp và trang /kiem-banh cần tới:
   [thuoc-tinh], #id, .lop, và NHIỀU LỚP DÍNH NHAU như `.kb-o.sua`. Gặp dạng
   khác thì NÉM LỖI chứ không lặng lẽ trả về rỗng, vì một bộ chọn gõ sai mà
   trả về rỗng sẽ làm ca kiểm xanh oan.

   Dạng nhiều lớp thêm ngày 06/09/2026: `/kiem-banh` bắt sự kiện bằng
   `ev.target.closest('.kb-o.sua')`, tức chỉ những ô SỬA ĐƯỢC mới mở ô nhập.
   Nếu chỉ đòi một lớp đầu thì ca kiểm sẽ mở được cả ô máy tự đếm - đúng cái
   mà màn thật không cho. */
function hopBoChon(el, chon) {
  var t = String(chon).trim();
  /* Danh sách ngăn cách bằng dấu phẩy: khớp một phần là khớp. Màn bếp viết
     closest('[data-m],[data-p],[data-dec]') rất nhiều chỗ.
     Thêm 06/09/2026 cho bộ ca kiểm màn tạo lệnh sản xuất (#206). */
  if (t.indexOf(',') >= 0) {
    var phan = t.split(',');
    for (var i = 0; i < phan.length; i++) {
      if (phan[i].trim() && hopBoChon(el, phan[i])) return true;
    }
    return false;
  }
  var m = /^\[([a-zA-Z0-9_-]+)\]$/.exec(t);
  if (m) return el.hasAttribute(m[1]);
  /* [thuoc-tinh="gia-tri"]: màn tạo lệnh dùng để tìm ô số lượng theo chỉ
     số dòng khi bấm cộng trừ. Thêm cho #206. */
  var mg = /^\[([a-zA-Z0-9_-]+)=(?:"([^"]*)"|'([^']*)'|([^\]]*))\]$/.exec(t);
  if (mg) return el.getAttribute(mg[1]) === (mg[2] != null ? mg[2] : mg[3] != null ? mg[3] : mg[4]);
  /* Nhiều thuộc tính nối liền [a="x"][b="y"]: khớp đủ mọi phần. Thêm v704 cho hopNutThay
     (chip Lệnh sản xuất data-f cùng data-v). Thêm mới, không đổi hành vi cũ. */
  var nhieu = t.match(/\[[^\]]+\]/g);
  if (nhieu && nhieu.length > 1 && nhieu.join('') === t) {
    return nhieu.every(function (p) { return hopBoChon(el, p); });
  }
  if (t.charAt(0) === '#') return el.getAttribute('id') === t.slice(1);
  if (/^(\.[A-Za-z0-9_-]+)+$/.test(t)) {
    var lop = String(el.getAttribute('class') || '').split(/\s+/);
    return t.slice(1).split('.').every(function (c) { return lop.indexOf(c) >= 0; });
  }
  /* Tên thẻ trần: `label`, `b`. Ca kiểm đọc số trên bảng theo NHÃN nhìn thấy
     được, đúng như người dùng nhìn, chứ không theo thuộc tính nội bộ. */
  if (/^[a-zA-Z][a-zA-Z0-9]*$/.test(t)) return el.tagName === t.toUpperCase();
  throw new Error(
    'DOM gia chi hieu [thuoc-tinh], #id, .lop, .lop.lop va ten the, khong hieu: ' + chon);
}

/* Doc HTML. Du cho markup ma man bep sinh ra: the mo co thuoc tinh trong nhay
   kep hoac nhay don, the dong, the rong. Khong lam comment, khong lam script,
   vi man bep khong sinh ra hai thu do. */
function doc(html, cha) {
  var goc = cha || new ElementGia('div');
  var ngan = [goc];
  var re = /<\/?([a-zA-Z][a-zA-Z0-9]*)((?:\s+[a-zA-Z0-9_:-]+(?:\s*=\s*(?:"[^"]*"|'[^']*'|[^\s>]+))?)*)\s*\/?>/g;
  var i = 0, m;
  while ((m = re.exec(html))) {
    var chu = html.slice(i, m.index);
    if (chu) ngan[ngan.length - 1]._chu += chu;
    i = m.index + m[0].length;
    var ten = m[1].toLowerCase();
    if (m[0].charAt(1) === '/') {
      /* <textarea>chữ</textarea>: chữ bên trong là value ban đầu, như trình
         duyệt (#456, 08/10/2026). Thêm mới, không đổi hành vi thẻ khác. */
      var dong = ngan[ngan.length - 1];
      if (ngan.length > 1 && dong.tagName === 'TEXTAREA') {
        dong.value = String(dong._chu || '').replace(/&quot;/g, '"').replace(/&lt;/g, '<').replace(/&gt;/g, '>').replace(/&amp;/g, '&');
      }
      /* <option selected>: value ban đầu của <select>, như trình duyệt (v992). */
      if (ngan.length > 1 && dong.tagName === 'SELECT') {
        var chon = dong.children.filter(function (c) { return c.tagName === 'OPTION' && c.hasAttribute('selected'); }).pop();
        if (chon) dong.value = chon.getAttribute('value') || '';
      }
      if (ngan.length > 1) ngan.pop();
      continue;
    }
    var el = new ElementGia(ten);
    docThuocTinh(m[2] || '', el);
    el.parentNode = ngan[ngan.length - 1];
    el.parentNode.children.push(el);
    if (el.tagName === 'INPUT' && el.getAttribute('value') != null) el.value = el.getAttribute('value');
    if (!VOID[ten] && m[0].slice(-2) !== '/>') ngan.push(el);
  }
  var duoi = html.slice(i);
  if (duoi) ngan[ngan.length - 1]._chu += duoi;
  return goc.children;
}

function docThuocTinh(chuoi, el) {
  var re = /([a-zA-Z0-9_:-]+)(?:\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+)))?/g;
  var m;
  while ((m = re.exec(chuoi))) {
    var v = m[2] != null ? m[2] : (m[3] != null ? m[3] : (m[4] != null ? m[4] : ''));
    el.attrs[m[1]] = v;
    /* Them 25/09/2026 (v530): trinh duyet doc thuoc tinh style thanh
       el.style. Khong co buoc nay thi el.style.display luon rong, va loi
       "hien lai muc bang display '' xoa mat display:flex" cua o tim
       (vgbNoiOTim) khong ca kiem nao thay duoc. Chi dien them, khong doi
       hanh vi cu: style truoc day luon la {} rong. */
    if (m[1] === 'style') {
      v.split(';').forEach(function (kv) {
        var j = kv.indexOf(':');
        if (j < 0) return;
        var k = kv.slice(0, j).trim().replace(/-([a-z])/g, function (_, c) { return c.toUpperCase(); });
        if (k) el.style[k] = kv.slice(j + 1).trim();
      });
    }
  }
}

function suKien(loai, them, dich) {
  var ev = {
    type: loai,
    target: dich || null,
    _daChan: false,
    _dungNoi: false,
    preventDefault: function () { ev._daChan = true; },
    stopPropagation: function () { ev._dungNoi = true; },
  };
  Object.keys(them || {}).forEach(function (k) { ev[k] = them[k]; });
  return ev;
}

function taiLieuGia() {
  var than = new ElementGia('body');
  return {
    body: than,
    createElement: function (t) { return new ElementGia(t); },
    getElementById: function (id) {
      var ra = null;
      di(than, function (n) { if (!ra && n.getAttribute('id') === id) ra = n; });
      return ra;
    },
    querySelectorAll: function (chon) { return than.querySelectorAll(chon); },
    querySelector: function (chon) { return than.querySelector(chon); },
    addEventListener: function () {},
    removeEventListener: function () {},
    get activeElement() { return _DANG_FOCUS; },
  };
}

module.exports = { ElementGia: ElementGia, taiLieuGia: taiLieuGia, suKien: suKien, doc: doc };
