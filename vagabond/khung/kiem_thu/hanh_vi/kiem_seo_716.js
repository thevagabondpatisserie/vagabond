/* Bo ca kiem v716: phep thuan cua bo tu kiem SEO (cong_cu/kiem_seo.cjs). Nap THAT tep do,
 * dua HTML mau vao va chot: doc dung H1, title, description, canonical, JSON-LD, so chu may
 * doc; bat dung tung loai loi; robots.txt; so voi moc.
 * Chay: node vagabond/khung/kiem_thu/hanh_vi/kiem_seo_716.js */
'use strict';
var path = require('path');
var GOC = path.resolve(__dirname, '..', '..', '..', '..');
var k = require(path.join(GOC, 'cong_cu', 'kiem_seo.cjs'));
var ch = require(path.join(GOC, 'cong_cu', 'seo', 'cau_hinh.json'));
var dat = 0, hong = 0;
function bang(mo, a, b) { if (JSON.stringify(a) !== JSON.stringify(b)) throw new Error(mo + ': duoc ' + JSON.stringify(a) + ', mong ' + JSON.stringify(b)); }
function ca(ten, ham) { try { ham(); dat++; } catch (e) { hong++; console.log('  HONG  ' + ten + '\n         ' + e.message); } }
var MIEN = 'https://thevagabondpatisserie.com';
function trang(o) {
  o = Object.assign({title: 'Classic Panettone · The Vagabond Pâtisserie', moTa: 'Panettone ủ men tự nhiên 48 giờ, làm thủ công tại The Vagabond Pâtisserie, 9 Trần Cao Vân, TP.HCM.',
    canonical: MIEN + '/mon/classic-panettone', h1: '<h1 class="x">Classic <b>Panettone</b></h1>', dau: '', than: '<p>Giá 680.000 đ &amp; giao tận nơi</p>'}, o);
  return '<!doctype html><html><head>' + (o.title === null ? '' : '<title>' + o.title + '</title>') + (o.moTa === null ? '' : '<meta name="description" content="' + o.moTa + '">')
    + (o.canonical ? '<link rel="canonical" href="' + o.canonical + '">' : '') + o.dau + '<style>.a{color:red}</style></head><body>' + o.h1 + o.than
    + '<script>var chuTrongScript = 1;</script><noscript>Cần bật JavaScript</noscript><footer>Chân trang không tính</footer></body></html>';
}
var LD = '<script type="application/ld+json">{"@context":"https://schema.org","@type":"Product","name":"Classic Panettone","image":["/a.jpg"],"brand":{"@type":"Brand","name":"The Vagabond Pâtisserie"},"offers":{"@type":"Offer","price":"680000","priceCurrency":"VND","availability":"https://schema.org/InStock"}}</script>';
function kiem(o, duong) { return k.kiemTrang({duong: duong || '/mon/classic-panettone', ma: 200, chuyen: [], html: trang(o)}, ch, MIEN); }

ca('trang dat: doc dung H1, title, description, so chu (bo head, script, noscript, footer), JSON-LD Product', function () {
  var t = kiem({dau: LD});
  bang('H1', t.h1, ['Classic Panettone']); bang('title', t.title, 'Classic Panettone · The Vagabond Pâtisserie');
  bang('so chu chi tinh than trang', t.chu, 'Classic Panettone Giá 680.000 đ & giao tận nơi'.length);
  bang('JSON-LD', t.jsonld, 'Product'); bang('khong loi, khong canh bao', [t.loi, t.canhBao], [[], []]);
});
ca('bat loi H1: khong co, rong, hai cai', function () {
  bang('khong co', kiem({dau: LD, h1: ''}).loi, ['không có H1']);
  bang('rong', kiem({dau: LD, h1: '<h1> <span></span></h1>'}).loi, ['H1 rỗng']);
  bang('hai cai', kiem({dau: LD, h1: '<h1>A</h1><h1></h1>'}).loi, ['có 2 H1']);
});
ca('bat title, description: thieu, qua ngan, qua dai', function () {
  bang('mat title la loi', kiem({dau: LD, title: null}).loi, ['không có title']);
  bang('title ngan', kiem({dau: LD, title: 'Đặt bánh'}).canhBao, ['title dài 8 ký tự']);
  bang('thieu description', kiem({dau: LD, moTa: null}).canhBao, ['không có description']);
  bang('description dai', kiem({dau: LD, moTa: new Array(171).join('a')}).canhBao, ['description dài 170 ký tự']);
});
ca('bat noindex, canonical lech, ma tra ve, vong chuyen huong', function () {
  bang('noindex', kiem({dau: LD + '<meta name="robots" content="noindex,nofollow">'}).loi, ['có noindex']);
  bang('canonical tro trang khac', kiem({dau: LD, canonical: MIEN + '/mon/khac'}).canhBao, ['canonical trỏ /mon/khac']);
  bang('thieu canonical', kiem({dau: LD, canonical: ''}).canhBao, ['không có canonical']);
  bang('/banh duoc tro ve trang chu', kiem({canonical: MIEN + '/', dau: '<script type="application/ld+json">{"@type":"Bakery","name":"a","address":"b","telephone":"c","openingHours":"d"}</script>'}, '/banh').canhBao, []);
  bang('/in-season/<banh> duoc tro ve /mon', kiem({}, '/in-season/classic-panettone').canhBao, []);
  var t = k.kiemTrang({duong: '/x', ma: 404, chuyen: [], vong: true, html: ''}, ch, MIEN);
  bang('404 va vong', t.loi.slice(0, 2), ['mã trả về 404', 'vòng chuyển hướng']);
});
ca('JSON-LD: /mon thieu gia, VND, brand; trang chu thieu thong tin tiem; cu phap hong', function () {
  var thieu = '<script type="application/ld+json">{"@type":"Product","name":"x","image":"a","offers":{"price":"0","priceCurrency":"USD","availability":"InStock"}}</script>';
  bang('Product thieu', kiem({dau: thieu}).canhBao, ['Product thiếu giá', 'Product thiếu VND', 'Product thiếu brand']);
  bang('khong co Product', kiem({}).canhBao, ['thiếu Product']);
  bang('trang chu thieu gio mo cua', kiem({canonical: MIEN + '/', dau: '<script type="application/ld+json">{"@graph":[{"@type":["Bakery","LocalBusiness"],"name":"a","address":{"streetAddress":"b"},"telephone":"c"}]}</script>'}, '/').canhBao, ['thông tin tiệm thiếu giờ mở cửa']);
  bang('cu phap hong', kiem({dau: '<script type="application/ld+json">{hong</script>'}).loi, ['JSON-LD hỏng cú pháp']);
});
ca('title, description trung giua cac trang; /banh la ban cua trang chu nen duoc trung', function () {
  var a = kiem({dau: LD}, '/mon/a'), b = kiem({dau: LD}, '/mon/b'), c = kiem({dau: LD}, '/banh');
  a.canhBao = []; b.canhBao = []; c.canhBao = [];
  k.kiemTrung([a, b, c], ch);
  bang('a', a.canhBao, ['title trùng /mon/b', 'description trùng /mon/b']); bang('/banh khong bi tinh', c.canhBao, []);
});
ca('robots.txt: can dong Sitemap, khong chan cac bot trong cau hinh', function () {
  bang('dat', k.kiemRobots('User-agent: *\nDisallow: /app\nDisallow: /login\nSitemap: ' + MIEN + '/sitemap.xml', ch), []);
  bang('thieu Sitemap', k.kiemRobots('User-agent: *\nDisallow: /app', ch), ['robots.txt thiếu dòng Sitemap']);
  bang('chan rieng GPTBot', k.kiemRobots('User-agent: *\nDisallow: /app\n\nUser-agent: GPTBot\nUser-agent: ClaudeBot\nDisallow: /\nSitemap: x', ch), ['robots.txt chặn GPTBot', 'robots.txt chặn ClaudeBot']);
  bang('chan ca site', k.kiemRobots('User-agent: *\nDisallow: /\nSitemap: x', ch).length, ch.bot_khong_duoc_chan.length);
});
ca('so voi moc: chi truot khi trang dang dat bi tut (mat H1, mat title, so chu giam qua nua, het 200)', function () {
  var moc = {'/a': {ma: 200, h1: true, title: true, chu: 1000}, '/b': {ma: 200, h1: false, title: true, chu: 100}};
  var tot = [{duong: '/a', ma: 200, h1: ['A'], title: 't', chu: 600}, {duong: '/b', ma: 200, h1: [], title: 't', chu: 90}, {duong: '/moi', ma: 200, h1: [], title: null, chu: 0}];
  bang('giam duoi nua chua truot; trang von khong dat va trang moi khong tinh', k.soMoc(tot, moc, ch), []);
  var tut = [{duong: '/a', ma: 200, h1: [''], title: null, chu: 499}, {duong: '/b', ma: 500, h1: [], title: 't', chu: 100}];
  bang('tut', k.soMoc(tut, moc, ch), ['/a: mất H1', '/a: mất title', '/a: số chữ máy đọc giảm từ 1000 còn 499', '/b: mã trả về 500']);
  bang('moc ghi lai tu ket qua', k.taoMoc(tot)['/a'], {ma: 200, h1: true, title: true, chu: 600});
});
ca('so voi moc (Codex #653): trang trong moc khong co ket qua, hoac mat khoi so do trang, la mot lan tut', function () {
  var moc = {'/': {ma: 200, h1: true, title: true, chu: 500}, '/dat-truoc': {ma: 200, h1: true, title: true, chu: 400}, '/banh': {ma: 200, h1: true, title: true, chu: 300}};
  var chiBanh = [{duong: '/banh', ma: 200, h1: ['B'], title: 't', chu: 300}];
  bang('so do chi con /banh: hai trang trong moc khong duoc kiem la tut', k.soMoc(chiBanh, moc, ch, ['/banh']),
    ['/: không có trong lần kiểm', '/: không còn trong sơ đồ trang', '/dat-truoc: không có trong lần kiểm', '/dat-truoc: không còn trong sơ đồ trang']);
  var du = [{duong: '/', ma: 200, h1: ['A'], title: 't', chu: 500}, {duong: '/dat-truoc', ma: 200, h1: ['D'], title: 't', chu: 400}, {duong: '/banh', ma: 200, h1: ['B'], title: 't', chu: 300}];
  bang('trang van mo nhung roi khoi so do trang', k.soMoc(du, moc, ch, ['/banh', '/']), ['/dat-truoc: không còn trong sơ đồ trang']);
  bang('/banh nam trong trang_them, khong can co trong so do trang', k.soMoc(du, moc, ch, ['/', '/dat-truoc']), []);
  bang('danh sach can doc gom ca trang trong moc', k.duongCanDoc(['/banh'], ch, moc), ['/banh', '/banh-si', '/dat-ban', '/thanh-vien', '/ung-tuyen', '/blog', '/', '/dat-truoc']);
});
ca('che do pr thieu tep moc thi bao loi, khong ngam cho qua (Codex #653)', function () {
  var r = require('child_process').spawnSync(process.execPath, [path.join(GOC, 'cong_cu', 'kiem_seo.cjs'), '--goc', 'http://127.0.0.1:9', '--che-do', 'pr',
    '--moc', path.join(GOC, 'cong_cu', 'seo', 'khong-co-tep-nay.json'), '--khong-trinh-duyet', '--dich', require('os').tmpdir() + '/seo-thu-moc'], {encoding: 'utf8', timeout: 60000});
  bang('ma thoat khac 0, noi ro thieu moc', [r.status !== 0, /Không có tệp mốc/.test(r.stdout + r.stderr)], [true, true]);
});
ca('lan kiem moi sang: khach khong mo duoc trang hoac khong thay H1 la loi moi; loi console chi la canh bao (Codex #653)', function () {
  var ds = [{duong: '/', loi: [], khach: ['khách không mở được trang: quá giờ']}, {duong: '/dat-truoc', loi: [], khach: ['khách không thấy H1 hiện ra']},
    {duong: '/uu-dai', loi: [], khach: ['lỗi console: x is not defined']}, {duong: '/banh', loi: ['không có H1']}];
  bang('loi moi', k.loiMoiCua(ds, ['LỖI: robots.txt thiếu dòng Sitemap', 'tệp khoá IndexNow mở được'], {da_biet: ['/banh: không có H1']}),
    ['/: khách không mở được trang: quá giờ', '/dat-truoc: khách không thấy H1 hiện ra', 'robots.txt thiếu dòng Sitemap']);
});
ca('cau hinh: nguong va danh sach trang dung yeu cau', function () {
  bang('nguong', ch.nguong, {title_ngan_nhat: 30, title_dai_nhat: 65, mo_ta_ngan_nhat: 70, mo_ta_dai_nhat: 160, chu_giam_qua: 0.5});
  /* v728: trang Blog vào danh sách tự kiểm. */
  bang('trang them', ch.trang_them, ['/banh', '/banh-si', '/dat-ban', '/thanh-vien', '/ung-tuyen', '/blog']);
  bang('bot', ch.bot_khong_duoc_chan, ['Googlebot', 'Bingbot', 'GPTBot', 'OAI-SearchBot', 'PerplexityBot', 'ClaudeBot', 'Google-Extended']);
  bang('hai link /mon ma cu', ch.mon_ma_cu.length, 2); bang('gia Googlebot va Bingbot', Object.keys(ch.may_doc), ['Googlebot', 'Bingbot']);
});
console.log('  v716 bo tu kiem SEO: ' + dat + ' ca dat, ' + hong + ' ca hong');
process.exitCode = hong ? 1 : 0;
