// Site ortak yardımcıları. Veri doğrudan depodan okunur: takvim.csv + icerik/<slug>.json
// Yeni içerik takvimde paylaşım günü gelince (İstanbul saatiyle) sitede kendiliğinden görünür; derleme yok.
const KOK = document.querySelector('meta[name=kok]')?.content || './';
const bugun = () => new Intl.DateTimeFormat('en-CA', { timeZone: 'Europe/Istanbul' }).format(new Date());
// İstanbul saatiyle "YYYY-MM-DD HH:MM"; içerik, takvimdeki paylaşım saati gelince görünür (öğle 13:00, akşam 20:00)
const simdi = () => bugun() + ' ' + new Intl.DateTimeFormat('en-GB', { timeZone: 'Europe/Istanbul', hour: '2-digit', minute: '2-digit', hour12: false }).format(new Date());
const SAAT = { ogle: '13:00', aksam: '20:00', sabah: '10:00' };
const kac = s => String(s ?? '').replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
const satirsiz = s => String(s ?? '').replace(/\n/g, ' ');

async function takvim() {
  const t = await (await fetch(KOK + 'takvim.csv', { cache: 'no-cache' })).text();
  const [bas, ...rows] = t.trim().split('\n').map(r => r.split(','));
  return rows.map(r => Object.fromEntries(bas.map((b, i) => [b.trim(), (r[i] || '').trim()])));
}
// yayınlanmış içerikler: tarihi bugün ya da önce olan (taslak hariç), en yeni önce; site/ekstra.json'daki eski içerikler de eklenir
async function yayinda() {
  const g = simdi(), gorulen = new Set(), liste = [];
  const rows = (await takvim()).filter(r => r.tarih + ' ' + (SAAT[r.slot] || '00:00') <= g && r.durum !== 'taslak').sort((a, b) => b.tarih.localeCompare(a.tarih));
  for (const r of rows) if (!gorulen.has(r.slug)) { gorulen.add(r.slug); liste.push({ slug: r.slug, tarih: r.tarih }); }
  try { for (const s of await (await fetch(KOK + 'site/ekstra.json')).json()) if (!gorulen.has(s)) { gorulen.add(s); liste.push({ slug: s, tarih: '' }); } } catch (e) {}
  return liste;
}
const icerik = async slug => (await fetch(KOK + 'icerik/' + slug + '.json')).json();
const kucuk = slug => KOK + 'site/kucuk/' + slug + '.jpg';
const kapak = slug => KOK + 'post/' + slug + '.jpg';
