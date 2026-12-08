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
    out.push({ b: Number(r[h.bloco]), s: s || 'livre', scan: r[h.scan_url] || '' });  // sem nomes no público
  }
  return json_({ ok: true, blocos: out, em: new Date().toISOString() });
}

function doPost(e) {
  let d;
  try { d = JSON.parse(e.postData.contents); } catch (err) { return json_({ ok: false, erro: 'Pedido inválido.' }); }
  const p = PropertiesService.getScriptProperties();
  if (String(d.codigo || '').trim().toUpperCase() !== String(p.getProperty('CODIGO')).toUpperCase())
    return json_({ ok: false, erro: 'Senha incorreta. Ela é divulgada no culto e no grupo da igreja.' });
  const tel = String(d.telefone || '').replace(/\D/g, '');
  const nome = String(d.nome || '').trim().slice(0, 80);
  const igreja = String(d.igreja || '').trim().slice(0, 60);
  if (!nome || tel.length < 10) return json_({ ok: false, erro: 'Preencha nome e WhatsApp com DDD.' });
  const publico = '';  // a página mostra só o status, sem nomes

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
    if (usados >= limite)
      return json_({ ok: false, erro: 'Este WhatsApp já tem um bloco reservado. Se precisar trocar, fale com a curadoria.' });
    const set = (col, val) => sh.getRange(linha + 1, h[col] + 1).setValue(val);
    set('status', 'reservado'); set('nome_publico', publico); set('igreja', igreja);
    set('nome_completo', nome); set('telefone', "'" + tel); set('reservado_em', new Date());
    return json_({ ok: true, bloco: Number(d.bloco) });
  } finally { lock.releaseLock(); }
}

/* ===================== Curadoria automática =====================
 * O script curadoria.py gera um PDF por bloco (ex. 126-JUI-020-001.pdf) e um relatorio.csv.
 * Se essa pasta estiver no Google Drive (Google Drive para computador), esta função:
 *   - para cada PDF pronto, compartilha como "qualquer pessoa com o link pode ver",
 *     cola o link em scan_url e marca o bloco como concluido;
 *   - para cada bloco que aparece no relatório ainda sem PDF (folhas faltando), marca como escrito.
 * Propriedade do script necessária: PASTA_DIGITALIZACOES = ID da pasta no Drive
 * (o trecho do endereço da pasta depois de /folders/).
 */
function onOpen() {
  SpreadsheetApp.getUi().createMenu('Mosaico')
    .addItem('Sincronizar digitalizações agora', 'sincronizarDigitalizacoes')
    .addItem('Ativar sincronização a cada hora', 'ativarSincronizacao')
    .addToUi();
}

function ativarSincronizacao() {
  ScriptApp.getProjectTriggers().filter(t => t.getHandlerFunction() === 'sincronizarDigitalizacoes')
    .forEach(t => ScriptApp.deleteTrigger(t));
  ScriptApp.newTrigger('sincronizarDigitalizacoes').timeBased().everyHours(1).create();
  aviso_('Sincronização automática ativada, a cada hora.');
}

function sincronizarDigitalizacoes() {
  const id = PropertiesService.getScriptProperties().getProperty('PASTA_DIGITALIZACOES');
  if (!id) return aviso_('Defina a propriedade PASTA_DIGITALIZACOES com o ID da pasta do Drive.');
  const pasta = DriveApp.getFolderById(id);
  const { sh, v, h } = tabela_();
  const linhaDe = {};
  for (let i = 1; i < v.length; i++) linhaDe[Number(v[i][h.bloco])] = i;
  const set = (i, col, val) => { sh.getRange(i + 1, h[col] + 1).setValue(val); v[i][h[col]] = val; };
  let concluidos = 0, escritos = 0;

  // 1. PDFs prontos -> concluido
  const arquivos = pasta.getFiles();
  while (arquivos.hasNext()) {
    const f = arquivos.next(), m = f.getName().match(/^(\d{3})-[A-Z0-9]{3}-\d{3}-\d{3}\.pdf$/);
    if (!m) continue;
    const i = linhaDe[Number(m[1])]; if (i === undefined) continue;
    const url = f.getUrl();
    if (v[i][h.scan_url] === url && String(v[i][h.status]).toLowerCase() === 'concluido') continue;
    try { f.setSharing(DriveApp.Access.ANYONE_WITH_LINK, DriveApp.Permission.VIEW); } catch (e) {}
    set(i, 'scan_url', url); set(i, 'status', 'concluido'); concluidos++;
  }

  // 2. relatório -> escrito (blocos recebidos que ainda não têm PDF)
  const rel = pasta.getFilesByName('relatorio.csv');
  if (rel.hasNext()) {
    const txt = rel.next().getBlob().getDataAsString('UTF-8').replace(/^﻿/, '');
    const linhas = Utilities.parseCsv(txt, ';'), cab = linhas.shift();
    const cb = cab.indexOf('bloco'), cs = cab.indexOf('situacao');
    linhas.forEach(r => {
      const i = linhaDe[Number(r[cb])]; if (i === undefined || r[cs] === 'ok') return;
      const st = String(v[i][h.status] || '').trim().toLowerCase();
      if (st === 'concluido' || st === 'escrito') return;
      set(i, 'status', 'escrito'); escritos++;
    });
  }
  aviso_(`Sincronização feita. ${concluidos} blocos concluídos e ${escritos} marcados como escritos.`);
}

function aviso_(msg) {
  try { SpreadsheetApp.getActive().toast(msg, 'Mosaico', 8); } catch (e) {}
  console.log(msg);
}
