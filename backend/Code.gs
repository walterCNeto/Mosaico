/**
 * Mosaico 2027 — backend de reservas (Google Apps Script ligado a uma Planilha Google).
 *
 * A planilha tem uma aba "blocos" com as colunas abaixo (a função configurar() cria o que faltar).
 * A página lê o estado público (GET) e reserva blocos (POST). Telefone e nome completo nunca saem da planilha.
 * A curadoria trabalha direto na planilha, mudando "status" e preenchendo "scan_url".
 *
 * Status: livre | reservado | escrito | concluido
 */
const ABA = 'blocos';
const COLUNAS = ['bloco', 'codigo', 'inicio', 'fim', 'versiculos', 'tipo', 'status',
                 'nome_publico', 'igreja', 'nome_completo', 'telefone', 'reservado_em', 'scan_url', 'obs'];
const LIVRES = ['', 'livre', 'a atribuir'];

function configurar() {
  const sh = SpreadsheetApp.getActive().getSheetByName(ABA) || SpreadsheetApp.getActive().insertSheet(ABA);
  const atual = sh.getLastColumn() ? sh.getRange(1, 1, 1, sh.getLastColumn()).getValues()[0] : [];
  COLUNAS.forEach(c => { if (atual.indexOf(c) < 0) sh.getRange(1, sh.getLastColumn() + 1).setValue(c); });
  const p = PropertiesService.getScriptProperties();
  if (!p.getProperty('CODIGO')) p.setProperty('CODIGO', 'TROCAR-ESTE-CODIGO');
  if (!p.getProperty('LIMITE_POR_TELEFONE')) p.setProperty('LIMITE_POR_TELEFONE', '1');
}

function tabela_() {
  const sh = SpreadsheetApp.getActive().getSheetByName(ABA);
  const v = sh.getDataRange().getValues(); const h = {};
  v[0].forEach((c, i) => h[String(c).trim()] = i);
  return { sh, v, h };
}

function json_(o) {
  return ContentService.createTextOutput(JSON.stringify(o)).setMimeType(ContentService.MimeType.JSON);
}

function doGet() {
  const { v, h } = tabela_();
  const out = [];
  for (let i = 1; i < v.length; i++) {
    const r = v[i], s = String(r[h.status] || '').trim().toLowerCase();
    if (LIVRES.indexOf(s) >= 0 && !r[h.scan_url]) continue;  // só manda o que mudou
    out.push({ b: Number(r[h.bloco]), s: s || 'livre', n: r[h.nome_publico] || '', ig: r[h.igreja] || '', scan: r[h.scan_url] || '' });
  }
  return json_({ ok: true, blocos: out, em: new Date().toISOString() });
}

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false, erro: 'Pedido inválido.' }); }
  const p = PropertiesService.getScriptProperties();
  if (String(d.codigo || '').trim().toUpperCase() !== String(p.getProperty('CODIGO')).toUpperCase())
    return json_({ ok: false, erro: 'Código do Mosaico incorreto. Ele é anunciado no culto e na secretaria.' });
  const tel = String(d.telefone || '').replace(/\D/g, '');
  const nome = String(d.nome || '').trim().slice(0, 80);
  const igreja = d.igreja === 'Moema' ? 'Moema' : d.igreja === 'Brooklin' ? 'Brooklin' : '';
  if (!nome || tel.length < 10 || !igreja) return json_({ ok: false, erro: 'Preencha nome, igreja e WhatsApp com DDD.' });
  const publico = d.mostrar ? String(d.nome_publico || nome).trim().slice(0, 40) : (igreja === 'Brooklin' ? 'Membro do Brooklin' : 'Membro de Moema');

  const lock = LockService.getScriptLock();
  if (!lock.tryLock(15000)) return json_({ ok: false, erro: 'Muita gente reservando agora. Tente de novo em alguns segundos.' });
  try {
    const { sh, v, h } = tabela_();
    const limite = Number(p.getProperty('LIMITE_POR_TELEFONE') || 1);
    let linha = -1, usados = 0;
    for (let i = 1; i < v.length; i++) {
      if (String(v[i][h.telefone]).replace(/\D/g, '') === tel) usados++;
      if (Number(v[i][h.bloco]) === Number(d.bloco)) linha = i;
    }
    if (linha < 0) return json_({ ok: false, erro: 'Bloco não encontrado.' });
    const r = v[linha];
    if (LIVRES.indexOf(String(r[h.status] || '').trim().toLowerCase()) < 0)
      return json_({ ok: false, erro: 'Este bloco acabou de ser reservado por outra pessoa. Escolha outro.' });
    if (String(r[h.tipo]) === 'reserva')
      return json_({ ok: false, erro: 'Este é um bloco de reserva, guardado para novos batizados. Fale com a curadoria.' });
    if (usados >= limite)
      return json_({ ok: false, erro: 'Este WhatsApp já tem um bloco reservado. Se precisar trocar, fale com a curadoria.' });
    const set = (col, val) => sh.getRange(linha + 1, h[col] + 1).setValue(val);
    set('status', 'reservado'); set('nome_publico', publico); set('igreja', igreja);
    set('nome_completo', nome); set('telefone', "'" + tel); set('reservado_em', new Date());
    return json_({ ok: true, bloco: Number(d.bloco), n: publico, ig: igreja });
  } finally { lock.releaseLock(); }
}
