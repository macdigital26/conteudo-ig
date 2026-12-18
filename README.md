# conteudo-ig

Imagens e planos de publicação do Instagram **@diogomachadomkt** (conta Windsor `17841455432093206`)
e da página de Facebook **Diogo Machado Anúncios Pagos** (conta Windsor `191860497337116`).

Este repositório é **público**: só entram aqui imagens que já foram ou vão ser publicadas,
sempre com matrículas, nomes de clientes, contactos e logos de stands tapados.
Os prints originais ficam no Google Drive do Diogo, na pasta **Prints wa prova social stands** (a antiga pasta `MACDIGITAL_CONTEUDO\provas` do PC foi lá junta), e nunca são copiados para aqui.

## Estrutura

| Pasta / ficheiro | Para quê |
|---|---|
| `assets/` | Logotipo e fontes da marca (Sora e Inter, iguais ao macdigital.pt) |
| `provas-publicadas/` | Recortes de prints já tapados, prontos a usar |
| `AAAA-MM/` | Slides dos carrosséis (JPEG 1080×1350) |
| `stories/` | Stories (HTML de origem + JPEG 1080×1920), um por dia, nome `AAAA-MM-DD` |
| `plano/semana-AAAA-MM-DD.json` | Plano de cada semana (segunda a domingo): stories, carrosséis, estado e registo |
| `tools/revista.py` + `tools/revista/*.json` | Gera os posts de notícia e os posts visuais de carros, mais a story de cada um (`python3 tools/revista.py tools/revista/<nome>.json`) |
| `assets/fotos/` | Fotos de carros criadas com IA (1440×1800), sem marcas nem matrículas |
| `historico.json` | Tudo o que já saiu: prints usados e temas usados, para não repetir |
| `temas.md` | Banco de temas por dia da semana |
| `tools/stories.py` | Gera e renderiza as stories de um plano |
| `tools/carrossel.py` + `tools/carrosseis/*.json` | Gera e renderiza os slides de um carrossel (`python3 tools/carrossel.py tools/carrosseis/<nome>.json`) |

Links públicos: `https://raw.githubusercontent.com/macdigital26/conteudo-ig/main/<caminho>`

## Rotação semanal das stories

- **Segunda** · Prova real: um print de cliente tapado.
- **Terça** · Dica rápida para stands.
- **Quarta** · Número real: só números confirmados pelo Diogo ou tirados de dados reais, nunca inventados.
- **Quinta** · Pergunta frequente ou mito.
- **Sexta** · Novo post: chamada para o carrossel da semana. Se não houver carrossel, outra dica.
- **Sábado** · Bastidores: como o Diogo trabalha.
- **Domingo** · Resumo da semana.

No dia em que sai um carrossel, a story desse dia passa a ser o "Novo post".

## Feed (por semana)

- **Terça** · Carrossel educativo (5 slides 1080×1350): dica, erros, mito, como funciona. Não precisa de material do Diogo.
- **Quinta** · Carrossel de prova ou caso real: 4–5 prints de clientes à volta de um tema; caso real só com números confirmados pelo Diogo. Se faltarem prints, passa a educativo e avisa-se o Diogo.
- **Reel de 15 em 15 dias**: na sexta de preparação manda-se ao Diogo um guião de 30–45 s (3–4 frases). Ele grava e põe o vídeo em `MACDIGITAL_CONTEUDO\videos`; legendas e corte com o AI Producer (OpusClip), e o Reel entra no plano da semana seguinte para aprovação. Publicação no Instagram com `create_video_post` e no Facebook com `create_reel`, a partir de um link público do vídeo.
- Nos dias de carrossel, a story desse dia é o "Novo post".

## Linha nova: notícias e carros (desde 2026-12-16)

Pedida pelo Diogo em 2026-12-15, para juntar à linha dos anúncios. Visual próprio: fundo claro, fotografia grande, placa de matrícula como etiqueta do tema. Gera-se com `tools/revista.py`.

- **Segunda · Notícia do setor** (3–4 slides): leis, IUC/ISV, apoios, elétricos, inspeções, mercado. O último slide diz sempre o que isso muda para um stand.
  - Cada facto é confirmado em pelo menos duas fontes fiáveis e recentes; os links ficam em `fontes` no plano e a fonte principal aparece no post. Medidas só propostas ou por regulamentar não se apresentam como certas.
  - Se não houver novidade relevante nessa semana, sai um tema explicativo sobre carros (ex.: autonomia no inverno, o que ver num elétrico usado). Nunca se enche com notícia fraca.
- **Sábado · Post visual de carro** (2–4 slides): foto grande, pouco texto, uma pergunta ou comparação que dê vontade de comentar.
- **Duas stories por dia, no mínimo**: a da rotação semanal (`stories`) e uma da linha nova (`stories_extra`, ficheiro `stories/AAAA-MM-DD-b.jpg`, fundo claro, com foto de carro sempre que fizer sentido). Segunda e sábado a extra chama para o post do dia; nos outros dias: curiosidade, verdade ou mito sobre carros, elétricos, pergunta, dica para quem compra.
- **Fotos**: criadas com IA no Canva (`generate-image`, 4:5), com carros genéricos, sem logótipos, matrículas nem pessoas, e espaço livre em cima. Não usar fotos dos carros dos clientes. A legenda diz sempre "Imagem ilustrativa criada com IA." Variar as fotos: a mesma não é capa duas vezes em 8 semanas.
  - O ambiente não descarrega ficheiros do Canva: num design 1080×1350, abrir uma transação, criar 9 páginas por foto com a imagem a 3240×4050 deslocada em grelha 3×3, pedir as miniaturas dessas páginas com `read-design` (480×600, ficam gravadas em tool-results), juntá-las em 1440×1800 e cancelar a transação.

- **Aprovação**: `stories_extra_pendentes` são stories ainda por aprovar, que a publicação diária ignora. Só depois do "aprovado" do Diogo passam para `stories_extra`.

- **Stories de venda (segunda e quinta)**, pedidas pelo Diogo em 2026-12-15: uma terceira story nesses dias, **além** das 7 de `stories` e das 7 extra (16 por semana). Entram também em `stories_extra`, ficheiro `stories/AAAA-MM-DD-c.jpg`, nunca com fundo coral (o Diogo não gostou), coral só no botão e estilo a variar de semana para semana (`"venda": true` em `tools/revista.py`, exemplo em `tools/revista/story-venda-2026-12-17.json`). Um só pedido por story ("Responde STAND"). Segunda: um problema do stand ou uma objeção. Quinta: a oferta, a seguir à prova social. Sem preços, sem promessas de vendas, sem urgência inventada e só com serviços confirmados pelo Diogo. Variar o ângulo todas as semanas.

- **Post de venda (sexta)**, além dos quatro carrosséis da semana: 3–4 slides. Roda quatro ângulos: a oferta, um problema do stand, uma objeção, o primeiro passo. Exemplo: `tools/revista/venda-eu-trato-dos-anuncios.json`.
  - **Serviço, confirmado pelo Diogo em 2026-12-15**: gestão de anúncios para stands; inclui edição de fotos e vídeos, criar e publicar o anúncio de cada carro e gerir o anúncio até o carro vender. Oferece uma análise do negócio e sugere uma estratégia.
  - **Contactos**: só mensagem (Instagram/Facebook). Nos posts de venda a palavra é ANÁLISE e nas stories de venda é STAND, para o Diogo perceber de onde vem cada contacto.
  - **Sem WhatsApp** (pedido do Diogo em 2026-12-18: raramente faz campanhas de WhatsApp): não mencionar o WhatsApp nem o número nos posts, stories, vídeos e legendas.
- **Curso (de 15 em 15 dias, à segunda)**, aprovado pelo Diogo em 2026-12-15: a story de venda dessa segunda promove o curso "Anúncios que vendem viaturas" (página macdigital.pt/promover). Começa a 2026-12-21 e repete a 2027-01-04, 2027-01-18, etc.; nas outras segundas sai a story de venda normal.
  - Dirigida a quem prefere fazer os próprios anúncios. Mostrar o endereço macdigital.pt/promover na imagem; só escrever "link na bio" depois de o Diogo confirmar que o link lá está.
  - Sem preço na story. Só afirmar o que a página diz na altura (ler `site/promover/index.html` do repositório macdigital-site). Não promover o outro curso nem misturar com o post de gestão.
- **Natal e Ano Novo**: a 2026-12-25 e a 2027-01-01 sai só a story de boas festas (já está em `stories_extra` nos planos dessas semanas, ficheiro `-festas.jpg`). Nesses dois dias não há entrada em `stories`, nem outra story, nem carrossel. O post de venda dessas duas sextas passa para quarta (23/12 e 30/12), e a 24/12 e 31/12 não sai story de venda.
- **Datas do ano**: ver `datas.md` em cada preparação semanal e incluir as que calham nessa semana.
- **Cara do Diogo** (pedido dele em 2026-12-15): usar fotos dele 2 vezes por semana no máximo, no post de venda, numa story de venda ou nos bastidores, sempre com fotos diferentes (roupa, sítio e pose). Geram-se no Canva (`generate-image` com `imageReferences`).
  - **Referências**: retrato real `MAHd1qO-Fr4` e a única foto gerada em que ele se reconheceu, `MAHd1h-gGDk` (`assets/fotos/diogo-secretaria.jpg`). Passar as duas. Se houver fotos reais do Diogo no Drive, usá-las de preferência.
  - **O que resultou**: interior, luz suave de janela, de frente, roupa lisa, expressão calma. **O que ele rejeitou**: exterior com sol e de perfil.
  - Comparar cada foto com o retrato real antes de a propor e deitar fora as que não se parecem. Enviar-lhe cada foto nova na aprovação semanal e perguntar se se reconhece. Se nenhuma servir, fazer a peça sem a cara dele.
  - Nunca encenar momentos que não aconteceram (clientes, entregas, stands com nome). Pôr sempre "Imagem criada com IA". Exemplo: `tools/revista/story-venda-2026-12-18.json` (`"cara": true`).
- **Vídeo ou carrossel** (combinado com o Diogo em 2026-12-15; prevalece sobre os formatos escritos noutros sítios): segunda (notícia) e sábado (carros) em vídeo; terça (dica) e quinta (prova) em carrossel; sexta (venda) alterna, uma semana carrossel, outra vídeo. Story de venda animada sempre que der.
  - Os vídeos entram em `reels` ({"data", "video": "reels/AAAA-MM-DD-nome.mp4", "legenda", "capa_ms"}; `capa_ms` é o instante, em milissegundos, em que o título já está completo, para a capa) e não em `carrosseis`. São 1080×1920, 30 fps, H.264 + AAC, 10 a 20 segundos, texto afastado do fundo e legível sem som. Stories em vídeo vão em `stories_extra` com `ficheiro` `.mp4`, no máximo 60 segundos.
  - **Música**: o Diogo não gostou da batida de `musica.py` (2026-12-18). Usar `musica_trap.py` (estilo hip-hop/trap ~105–110 BPM, 808, hi-hats com rolos e sinos, como a referência que ele mandou), que é o padrão de `cenas.py`; variar `variante` e `bpm` de vídeo para vídeo.
  - **Carros inteiros**: nos vídeos e posts visuais de carros, o carro aparece todo, sem cortes (`"inteiro": true` em `cenas.py`).
  - Geradores e exemplos: `tools/animados/` (`reels.py`, `anim.py`, `musica.py`, e `cenas.py`, que monta o vídeo e a música a partir de um JSON de cenas, ex.: `tools/animados/reel-eletricos-novembro.json`). Ver fotogramas antes de gravar. A música é sempre original, feita com `musica.py`; variar de vídeo para vídeo.
  - O mesmo tema pode sair nos dois formatos com 2 a 3 semanas de intervalo, nunca no mesmo dia.
  - Voz: só a do próprio Diogo, gravada por ele. Nunca voz sintética nem boca animada.
- **Variar os estilos** (pedido do Diogo em 2026-12-15): não fixar o fundo escuro nem nenhum outro. Alternar fotografia grande, fundos claros, cores tiradas da própria foto e fundo escuro, sem repetir o mesmo estilo em dois posts ou duas stories novas seguidas. Nunca fundo coral.
- `carrosseis_pendentes` funciona como `stories_extra_pendentes`: só passa para `carrosseis` depois do "aprovado" do Diogo.

## Regras para não cansar quem segue

- Nenhum print é usado duas vezes (ver `historico.json` → `prints_usados`). A pasta do Drive pode ter duplicados: ignorar ficheiros com o mesmo nome ou a mesma imagem, e comparar com os recortes de `provas-publicadas/` as entradas de `prints_usados` sem nome de ficheiro. Em `prints_usados` regista-se sempre o nome exato do ficheiro do Drive.
- Nenhum tema de dica, pergunta ou bastidores se repete antes de 8 semanas.
- Linguagem da marca: PT-PT, natural, frases curtas, tratamento por "tu". Sem números inventados, sem promessas de resultados.
- **Nunca publicar valores**: nem preços do serviço, nem avenças, nem orçamentos ou investimento em anúncios (€ por dia, € por mês, IVA, etc.). **Exceção** (autorizada pelo Diogo em 2026-12-15): valores públicos, como escalões de impostos, apoios do Estado ou preços oficiais, nos posts e stories de notícias. Os valores são dados pelo Diogo a cada pessoa, depois de falar com ela. Isto vale para stories, carrosséis, legendas, Reels e guiões.
- Sem stickers: as stories publicadas pela API não suportam sondagens nem links.
- Nada de informação interna no conteúdo publicado (stories, carrosséis, capas de Reels): nem dia da semana, nem tipo de conteúdo (ex.: "Segunda · Resultado real", "Quinta · Prova", "Educativo"), nem notas do plano. O campo `tag` das stories é só para o plano e não aparece na imagem. Nos carrosséis só pode haver a numeração do slide (ex.: "1/5").

## Fluxo

1. **Sexta de manhã (tarefa agendada "Preparação semanal de conteúdo")**: escolhe os temas, prepara e tapa os prints, escreve o plano da semana seguinte com `"estado": "pendente"`, renderiza com `python3 tools/stories.py plano/semana-AAAA-MM-DD.json`, faz commit e push, e envia as imagens ao Diogo para aprovação.
2. **O Diogo aprova** nessa conversa, ou pede alterações. Só depois do "aprovado" o plano passa a `"estado": "aprovado"` (commit e push).
3. **Todos os dias (tarefa agendada "Publicação diária Instagram e Facebook")**: se o plano da semana estiver aprovado, publica as stories do dia (`stories` e `stories_extra`) e os carrosséis do dia no Instagram e no Facebook, e regista os IDs em `registo` dentro do plano. Nunca publica duas vezes a mesma coisa.

## Publicação (Windsor.ai)

- Story no Instagram: `instagram` / `create_story` com `image_url`.
- Story no Facebook: `facebook_organic` / `create_photo_story` com `image_url`.
- Carrossel no Instagram: `instagram` / `create_carousel_post` com `items` (`image_url`, `alt_text`) e `caption`.
- Carrossel no Facebook: `facebook_organic` / `create_multi_photo_post` com `photos` e `message`.
