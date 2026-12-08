# Mosaico 2027

Uma Bíblia inteira escrita à mão, na Almeida Revista e Atualizada (ARA), pelos membros da comunidade da Igreja Adventista do Brooklin, com conclusão prevista para o Natal de 2027.

Cada membro recebe um trecho contínuo de cerca de 57 versículos, escreve em uma folha padronizada durante as sessões nas igrejas, e o conjunto vira uma coleção encadernada, um painel-mosaico e uma página pública com todo o registro da jornada.

## Números de referência

| Item | Valor |
|---|---|
| Versículos | 31.102 |
| Capítulos | 1.189 |
| Membros (estimativa preliminar) | 500 |
| Blocos totais | 550 (50 a mais que os membros, todos livres) |
| Média por bloco | 56,549 versículos |
| Cortes no fim de capítulo | 86,703% |
| Tempo de escrita por pessoa | 2 a 3 horas |

## Estrutura

```
planejamento/   decisões e desenho do projeto (um arquivo por tema)
dados/          distribuição dos blocos (CSV) gerada pelo script
scripts/        distribuir.py
registro/       diário, pauta editorial, termos e modelos de captação
docs/           página pública do projeto (GitHub Pages), com o mosaico e as reservas
backend/        Apps Script da planilha de reservas e curadoria
IDEIAS.md       backlog de ideias ainda não decididas
```

## Como gerar a distribuição

```bash
pip install pythonbible reportlab qrcode shapely pillow numpy
python scripts/distribuir.py --membros 500 --reserva 0.10
```

Quando a secretaria fechar o número real de participantes, basta rodar de novo com o valor correto.

Os outros scripts (rodar de dentro de `scripts/`):

```bash
python plano_leitura.py      # plano de leitura semanal e pauta editorial base
python exportar_site.py      # atualiza os dados da página depois de mexer nos CSVs
python gerar_folhas.py --modelo   # folha padrão em branco (A4)
python gerar_folhas.py --bloco 1  # folhas de um bloco com cabeçalho e QR
python gerar_folhas.py --todos --saida docs/folhas  # PDFs de todos os blocos para a página
python gerar_mosaico.py           # desenho do mosaico (peças e revelação)
python curadoria.py PASTA_DO_SCANNER --saida PASTA_NO_DRIVE   # curadoria (ver planejamento/11-curadoria.md)
```

As reservas e o status de cada bloco vivem na planilha da curadoria (ver `backend/LEIAME.md`), e a página lê a planilha a cada visita.

## Página do projeto

Ative em Settings → Pages → Source `main` / pasta `/docs`. A página fica em `https://waltercneto.github.io/Mosaico/`.
