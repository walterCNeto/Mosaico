// Mosaico 2027 — mapa interativo, reservas e revelação
(() => {
  const CFG = window.MOSAICO || {};
  const API = CFG.API_URL || "";
  const PREVIA = new URLSearchParams(location.search).has("previa");
  const NS = "http://www.w3.org/2000/svg";
  const CONCLUIDO = new Set(["concluido", "concluído", "revisado", "digitalizado", "encadernado"]);
  const MISTURA = ["#1f3a5f", "#d4a017", "#2d5a87", "#e0b13a", "#3a4f8a", "#c8891c", "#264653", "#f0c75e", "#3b3561", "#b8860b"];
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString("pt-BR");
  const j = p => fetch(p, { cache: "no-store" }).then(r => r.json());

  let blocos = [], pecas = [], els = [], sel = null;
  const rotulo = { livre: "livre", reservado: "reservado", escrito: "escrito", concluido: "concluído" };

  const estado = b => b.s === "a atribuir" || !b.s ? "livre" : CONCLUIDO.has(b.s) ? "concluido" : b.s;

  function cor(b, i) {
    const e = PREVIA ? "concluido" : estado(b);
    if (e === "concluido") {
      const todos = blocos.every(x => CONCLUIDO.has(x.s));
      return CFG.REVELACAO === "final" && !todos && !PREVIA ? MISTURA[i % MISTURA.length] : pecas[i].cor;
    }
    return { livre: "#e8e1d2", reservado: "#d6d0c4", escrito: "#a9a294" }[e] || "#e8e1d2";
  }

  function pintar() {
    let vers = 0; const cont = { livre: 0, reservado: 0, escrito: 0, concluido: 0 };
    blocos.forEach((b, i) => {
      const e = estado(b); cont[e] = (cont[e] || 0) + 1;
      if (e === "concluido") vers += b.n;
      const el = els[i]; el.setAttribute("fill", cor(b, i));
      el.classList.toggle("res", b.t === "reserva" && e === "livre");
    });
    const total = blocos.reduce((s, b) => s + b.n, 0), pct = vers / total * 100;
    $("escritos").textContent = fmt(vers);
    $("total").textContent = fmt(total);
    $("pct").textContent = Math.floor(pct) + "%";  // arredonda para baixo, 100% só quando tudo estiver concluído
    $("barra").style.width = pct + "%";
    $("c-livre").textContent = cont.livre; $("c-res").textContent = cont.reservado;
    $("c-esc").textContent = cont.escrito; $("c-conc").textContent = cont.concluido;
    if (cont.concluido === blocos.length) document.body.classList.add("revelado");
  }

  function desenhar(m) {
    const svg = $("mosaico"); svg.setAttribute("viewBox", `0 0 ${m.w} ${m.h}`);
    pecas = m.pecas;
    pecas.forEach((p, i) => {
      const el = document.createElementNS(NS, "polygon");
      el.setAttribute("points", p.p); el.dataset.i = i;
      el.addEventListener("mouseenter", () => {
        const b = blocos[i]; $("dica").textContent = `Bloco ${b.b} · ${b.i} a ${b.f} · ${rotulo[estado(b)] || ""}`;
      });
      el.addEventListener("click", () => abrir(i));
      svg.appendChild(el); els.push(el);
    });
  }

  function abrir(i) {
    const b = blocos[i], e = estado(b);
    if (sel !== null) els[sel].classList.remove("sel");
    sel = i; els[i].classList.add("sel"); els[i].parentNode.appendChild(els[i]);
    $("p-rot").textContent = `Bloco ${b.b} · ${b.v}`;
    $("p-trecho").textContent = `${b.i} a ${b.f}`;
    $("p-info").textContent = `${b.n} versículos · código ${b.c}`;
    const caps = (b.caps || []).map(([n, u]) => `<a href="${u}" target="_blank" rel="noopener">${n}</a>`).join(" · ");
    const corpo = $("p-corpo"); corpo.innerHTML = "";
    const base = caps ? `<div class="caps"><span>Texto para copiar, na Almeida Revista e Atualizada (ARA):</span> ${caps}</div>` : "";
    const pdf = `<a class="btn" href="${b.pdf}" download="${b.pdf.split("/").pop()}">Baixar as folhas (PDF)</a>
      <a class="btn sec" href="https://github.com/walterCNeto/Mosaico/blob/main/planejamento/09-padrao-de-escrita.md" target="_blank" rel="noopener">Como escrever</a>`;
    if (e === "livre" && b.t === "reserva") {
      corpo.innerHTML = `<p>Este bloco está guardado para quem chegar à comunidade durante o ano. Se é o seu caso, fale com a curadoria.</p>`;
    } else if (e === "livre") {
      corpo.innerHTML = API ? formulario() : `<p>Este trecho está livre. As reservas abrem no culto de lançamento.</p>`;
    } else if (e === "concluido") {
      const id = (String(b.scan || "").match(/\/d\/([\w-]{20,})/) || String(b.scan || "").match(/[?&]id=([\w-]{20,})/) || [])[1];
      corpo.innerHTML = `<p>Trecho concluído. Esta peça já está no mosaico.</p>` +
        (id ? `<div class="paginas"><iframe src="https://drive.google.com/file/d/${id}/preview" title="Páginas manuscritas do bloco ${b.b}" loading="lazy" allow="autoplay"></iframe></div>
               <div class="acoes"><a class="btn sec" href="https://drive.google.com/file/d/${id}/view" target="_blank" rel="noopener">Abrir em tela cheia</a></div>`
            : b.scan ? `<div class="acoes"><a class="btn" href="${esc(b.scan)}" target="_blank" rel="noopener">Ver as páginas</a></div>` : "");
    } else {
      const txt = e === "escrito" ? "Trecho escrito, aguardando a curadoria."
        : b.recem ? "Pronto, o trecho é seu. Baixe as folhas, imprima e leve para a sessão de escrita." : "Este trecho já está reservado.";
      corpo.innerHTML = `<p>${txt}</p><div class="acoes">${pdf}</div>
        <p class="rot nota">Imprima em A4, 120 g, tamanho real (100%). Cada folha traz o trecho, o QR code e o número de sequência, que usamos para ordenar tudo na digitalização.</p>`;
    }
    corpo.insertAdjacentHTML("beforeend", base);
    if (e === "livre" && API) ligarFormulario(b);
    const p = $("painel"); p.style.display = "block"; p.scrollIntoView({ behavior: "smooth", block: "nearest" });
    history.replaceState(null, "", "#bloco-" + b.b);
  }

  const esc = s => String(s).replace(/[&<>"']/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c]));

  const formulario = () => `
    <p>Este trecho está livre. Reserve para você.</p>
    <form id="f-res" class="form" novalidate>
      <label class="campo"><span>Nome completo</span>
        <input name="nome" required maxlength="80" autocomplete="name"></label>
      <label class="campo"><span>Igreja ou grupo</span>
        <input name="igreja" maxlength="60" autocomplete="off" placeholder="Opcional"></label>
      <label class="campo"><span>WhatsApp com DDD</span>
        <input name="telefone" required inputmode="tel" autocomplete="tel" placeholder="(11) 91234-5678" maxlength="16"></label>
      <label class="campo"><span>Senha</span>
        <input name="codigo" required autocomplete="off" autocapitalize="characters">
        <small>Divulgada no culto e no grupo da igreja</small></label>
      <div class="rodape">
        <button class="btn" type="submit">Reservar este trecho</button>
        <p id="f-msg" role="status"></p>
      </div>
      <small class="campo inteiro" style="color:var(--suave)">Nome completo e WhatsApp ficam só com a curadoria, para contato sobre as sessões de escrita.</small>
    </form>`;

  function ligarFormulario(b) {
    const f = $("f-res"), msg = $("f-msg");
    f.telefone.addEventListener("input", () => {
      const d = f.telefone.value.replace(/\D/g, "").slice(0, 11);
      f.telefone.value = d.length > 6 ? `(${d.slice(0, 2)}) ${d.slice(2, d.length - 4)}-${d.slice(-4)}` : d.length > 2 ? `(${d.slice(0, 2)}) ${d.slice(2)}` : d;
    });
    f.addEventListener("submit", async ev => {
      ev.preventDefault(); msg.className = "";
      const falta = !f.nome.value.trim() ? f.nome
        : f.telefone.value.replace(/\D/g, "").length < 10 ? f.telefone : !f.codigo.value.trim() ? f.codigo : null;
      if (falta) { msg.className = "erro"; msg.textContent = falta === f.codigo ? "Digite a senha." : "Preencha os campos que faltam."; falta.focus(); return; }
      msg.textContent = "Reservando…"; f.querySelector("button").disabled = true;
      const d = { bloco: b.b, nome: f.nome.value, igreja: f.igreja.value, telefone: f.telefone.value,
                  codigo: f.codigo.value };
      try {
        const r = await fetch(API, { method: "POST", body: JSON.stringify(d) }).then(r => r.json());
        if (!r.ok) throw new Error(r.erro || "Não foi possível reservar.");
        b.s = "reservado"; b.recem = true; pintar(); abrir(b.b - 1);
      } catch (e) { msg.className = "erro"; msg.textContent = e.message; f.querySelector("button").disabled = false; }
    });
  }

  function buscar() {
    const q = $("busca").value.trim(); if (!q) return;
    const n = parseInt(q, 10);
    const t = q.toLowerCase();
    let i = !isNaN(n) && String(n) === q ? n - 1 : blocos.findIndex(b => `${b.i} ${b.f}`.toLowerCase().includes(t));
    if (blocos[i]) abrir(i); else $("dica").textContent = "Nada encontrado com esse número ou livro.";
  }

  Promise.all([j("data/blocos.json"), j("data/mosaico.json"), API ? j(API).catch(() => null) : Promise.resolve(null)])
    .then(([bs, m, vivo]) => {
      blocos = bs;
      if (vivo && vivo.blocos) vivo.blocos.forEach(x => { const b = blocos[x.b - 1]; if (b) Object.assign(b, { s: x.s, scan: x.scan }); });
      desenhar(m); pintar();
      $("ir").onclick = buscar; $("busca").onkeydown = ev => { if (ev.key === "Enter") buscar(); };
      const h = location.hash.match(/bloco-(\d+)/); if (h && blocos[h[1] - 1]) abrir(h[1] - 1);
    });
})();
