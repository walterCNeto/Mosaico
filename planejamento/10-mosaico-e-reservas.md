# 10. O mosaico, as reservas e a curadoria

## Toda a Bíblia ao mesmo tempo

Não existe ordem de escrita. Cada membro escolhe e reserva um trecho livre na página, e a Bíblia inteira é escrita em paralelo ao longo do ano. O plano de leitura semanal continua em ordem, mas é independente da escrita.

## Reserva com nome

- Ao clicar numa peça livre, a pessoa preenche nome completo, igreja, WhatsApp, o nome que vai aparecer, a igreja ou grupo (opcional) e o código do Mosaico anunciado no culto.
- Quem não quer o nome exposto marca "prefiro não mostrar" e aparece como "Membro da comunidade".
- Cada WhatsApp reserva um bloco (ajustável), para ninguém segurar vários trechos.
- Os blocos de reserva (50) não aparecem para reserva livre e ficam para quem chegar à comunidade durante o ano, liberados pela curadoria.
- Nome completo e WhatsApp ficam só na planilha da curadoria. A página mostra apenas o nome de exibição.
- Montagem técnica em `backend/LEIAME.md`.

## Estados de cada peça

| Estado | Cor na página | Quem muda |
|---|---|---|
| Livre | bege claro | — |
| Reservado | cinza claro, com o nome | o membro, pela página |
| Escrito | cinza mais escuro, aguardando curadoria | curadoria, ao receber o envelope |
| Concluído | a cor definitiva da peça no vitral | curadoria, depois de revisar e digitalizar |

A peça só ganha cor depois da curadoria. É isso que garante que o mosaico final corresponde a páginas de fato escritas e conferidas.

## A revelação

As 550 peças formam um vitral em azuis com o nome **JESUS** em dourado. As peças são irregulares, desenhadas sobre uma grade tremida, como nos mosaicos de pedra, e seguem a ordem da Bíblia em linhas, com Gênesis no canto superior esquerdo e Apocalipse no inferior direito.

Há dois modos, definidos em `docs/config.js`.

- **Gradual (padrão).** Cada peça concluída já mostra a cor definitiva, e o nome vai surgindo aos poucos durante o ano. As pessoas começam a perceber as letras em algum momento, o que gera conversa e expectativa.
- **Final.** As peças concluídas recebem cores misturadas do vitral, sem distinguir letra e fundo, e o nome só aparece quando a última peça for concluída, no culto de dedicação.

A comissão vê o mosaico completo em `waltercneto.github.io/Mosaico/?previa=1`. A imagem do mosaico completo também está em `docs/data/mosaico-previa.png`, útil para o painel físico.

## Se o número de membros mudar

Rodar de novo, nesta ordem, `distribuir.py --membros N`, `gerar_mosaico.py`, `gerar_folhas.py --todos --saida docs/folhas` e `exportar_site.py`, e reimportar o CSV na planilha **antes** de abrir as reservas. Depois que as reservas abrirem, a distribuição não muda mais. Novos batizados entram pelos blocos de reserva.
