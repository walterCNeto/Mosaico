# Backend de reservas (Google Planilhas + Apps Script)

A página do Mosaico é estática (GitHub Pages) e não grava nada sozinha. As reservas ficam numa Planilha Google, e um pequeno script publicado como "app da Web" faz a ponte. É gratuito e a curadoria trabalha direto na planilha.

## Montagem (uns 15 minutos, uma vez só)

1. Crie uma Planilha Google chamada **Mosaico 2027 — controle**, na conta da igreja ou do projeto.
2. Renomeie a primeira aba para `blocos` e importe `dados/distribuicao.csv` nela (Arquivo → Importar → Substituir a página atual, separador ponto e vírgula).
3. Em Extensões → Apps Script, apague o conteúdo e cole o `Code.gs` deste diretório. Salve.
4. Escolha a função `configurar` no menu e clique em Executar. Autorize. Isso cria as colunas que faltam.
5. Em Configurações do projeto → Propriedades do script, troque `CODIGO` pela senha do Mosaico, divulgada no culto (ex. `EFATA27`). `LIMITE_POR_TELEFONE` define quantos blocos cada WhatsApp pode reservar.
6. Implantar → Nova implantação → Tipo "App da Web". Executar como **eu**, acesso **qualquer pessoa**. Copie a URL que termina em `/exec`.
7. Cole essa URL em `docs/config.js`, no campo `API_URL`, faça commit e push.

A cada mudança no `Code.gs` é preciso criar uma nova versão em Implantar → Gerenciar implantações, mantendo a mesma URL.

## Rotina da curadoria na planilha

| Ação | O que mudar |
|---|---|
| Membro entregou as folhas | `status` = `escrito` |
| Páginas revisadas e digitalizadas | `status` = `concluido` e o link da pasta do Drive em `scan_url` |
| Liberar um bloco (desistência) | apagar `status`, `nome_publico`, `igreja`, `nome_completo`, `telefone`, `reservado_em` |
| Reservar para quem não usa internet | preencher os campos à mão com `status` = `reservado` |

A página lê a planilha a cada visita, então a peça muda de cor assim que o status vira `concluido`.

## Privacidade

- O GET público devolve só bloco, status e link das digitalizações, sem nenhum nome.
- Nome completo e WhatsApp ficam só na planilha, visíveis para quem tem acesso a ela.
- A pasta do Drive com as digitalizações precisa estar compartilhada como "qualquer pessoa com o link pode ver".

## Área da curadoria no site

1. Em Propriedades do script, crie `SENHA_ADMIN` com uma senha só do organizador (diferente da senha dos membros).
2. No rodapé do site, clique em **Área da curadoria** e entre com essa senha. Aparece a faixa vermelha "Modo curadoria".
3. Ao abrir uma peça reservada, escrita ou concluída, você vê nome, WhatsApp e data da reserva, e o botão **Liberar este trecho** (pede confirmação com um segundo clique).
4. Liberar volta o bloco para `livre`, apaga os dados da reserva e manda para a lixeira do Drive o PDF e as imagens do bloco, para a sincronização não concluí-lo de novo. Os arquivos ficam 30 dias na lixeira do Drive, caso precise recuperar.

O modo curadoria vale só naquela aba do navegador e sai ao clicar em **Sair** ou fechar a aba.
