# 11. Curadoria automatizada

O curador recebe os envelopes, revisa, digitaliza e publica. A parte de organizar, padronizar, nomear e atualizar planilha e site é automática.

## Montagem (uma vez)

1. **Python no computador do curador**
   ```
   pip install -r scripts/requirements-curadoria.txt
   ```
2. **Google Drive para computador** instalado, com uma pasta **Mosaico - digitalizacoes** (sem acento, para o atalho do Windows funcionar) em Meu Drive. Ela aparece no Windows como `G:\Meu Drive\Mosaico - digitalizacoes` (a letra pode mudar).
3. **Apps Script**, colar a versão nova do `backend/Code.gs`, salvar e publicar nova versão. Em Propriedades do script, criar `PASTA_DIGITALIZACOES` com o ID da pasta (o trecho do endereço depois de `/folders/`). Na planilha, recarregar a página e usar o menu **Mosaico → Ativar sincronização a cada hora**. Na primeira vez o Google pede autorização de novo, agora para o Drive.
4. **Atalho**, ajustar as duas pastas no `scripts/curadoria.bat`.

## Rotina

1. **Receber** o envelope e conferir rubricas e assinatura.
2. **Revisar** o texto contra a ARA (equipe de revisores, se houver).
3. **Escanear ou fotografar** as folhas para a pasta do scanner, em qualquer ordem, com qualquer nome, em JPG, PNG, TIF, HEIC ou PDF de várias páginas. Pode misturar blocos, folhas de cabeça para baixo e fotos de celular com a mesa aparecendo.
4. **Rodar** o `curadoria.bat` (ou arrastar a pasta do scanner para cima dele).
5. Pronto. Em até uma hora (ou na hora, pelo menu Mosaico → Sincronizar digitalizações agora), a planilha e o site se atualizam.

## O que o script faz

| Etapa | Como |
|---|---|
| Identificar a folha | lê o QR (`MOSAICO\|126\|JUI-020-001\|03\|09`), mesmo com a folha girada |
| Endireitar | gira até o QR ficar no canto superior direito |
| Foto de celular | encontra a página na foto e corrige a perspectiva |
| Padronizar | A4 a 300 dpi, tons de cinza, remove sombra e fundo amarelado |
| Organizar | `imagens/126/126-03.jpg` e `126-JUI-020-001.pdf` com as folhas em ordem |
| Conferir | `relatorio.csv` com folhas recebidas, faltando e repetidas |
| Separar problemas | imagens sem QR legível vão para `sem_qr/` |

## O que a planilha faz sozinha

| Situação no relatório | Status na planilha | No site |
|---|---|---|
| Bloco com PDF pronto | `concluido`, com o link do PDF em `scan_url` | peça colorida e botão "Ver as páginas" |
| Bloco recebido com folha faltando | `escrito` | peça cinza-escuro |

## Regras de conferência

- **Faltam folhas no meio** (ex. tem 01, 02 e 04): o PDF não é gerado. Escanear a folha que falta e rodar de novo.
- **Parece incompleto**: menos folhas do que o mínimo plausível para o número de versículos (uma folha para cada 14 versículos). Se você conferiu e está certo, rode com `--aceitar 126`.
- A última folha de cada bloco é de folga e pode voltar em branco. Folha em branco não precisa ser escaneada.
- Rodar de novo é seguro. Uma folha reescaneada substitui a anterior.
