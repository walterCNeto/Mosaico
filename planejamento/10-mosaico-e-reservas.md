# 10. O mosaico, as reservas e a curadoria

## Toda a Bíblia ao mesmo tempo

Não existe ordem de escrita. Cada membro escolhe e reserva um trecho livre na página, e a Bíblia inteira é escrita em paralelo ao longo do ano. O plano de leitura semanal continua em ordem, mas é independente da escrita.

## Reserva

- Ao clicar numa peça livre, a pessoa preenche nome completo, WhatsApp, igreja ou grupo (opcional) e a senha do Mosaico divulgada no culto e no grupo da igreja.
- A página não mostra nomes. Cada peça aparece só com o status (livre, reservado, escrito, concluído). Quem é o dono de cada trecho fica na planilha da curadoria.
- Cada WhatsApp reserva um bloco (ajustável), para ninguém segurar vários trechos.
- Os 550 blocos ficam livres para todos. Como são cerca de 500 pessoas, sobram uns 50 para quem chegar durante o ano. Se sobrarem blocos em outubro, a curadoria pode oferecê-los como segundo trecho.
- Montagem técnica em `backend/LEIAME.md`.

## Estados de cada peça

| Estado | Cor na página | Quem muda |
|---|---|---|
| Livre | bege claro | — |
| Reservado | cinza claro | o membro, pela página |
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

Rodar de novo, nesta ordem, `distribuir.py --membros N`, `gerar_mosaico.py`, `gerar_folhas.py --todos --saida docs/folhas` e `exportar_site.py`, e reimportar o CSV na planilha **antes** de abrir as reservas. Depois que as reservas abrirem, a distribuição não muda mais. Quem chegar depois escolhe um dos blocos que ainda estiverem livres.
