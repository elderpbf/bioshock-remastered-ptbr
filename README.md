Download: https://github.com/elderpbf/bioshock-remastered-ptbr/releases/latest/download/BioShock-Remastered-PTBR.zip

BioShock: Legacy Edition (antigo BioShock Remastered) em português do Brasil
============================================================================

Tradução de fã, gratuita, sem ligação com a 2K. Traduz legendas, menus, objetivos, diários, placas,
pôsteres e as legendas dos vídeos: a abertura no avião, os três finais, os vídeos dos plasmídeos e
os comentários dos desenvolvedores.

Foi feita com o Claude a partir dos arquivos em inglês do próprio jogo. As placas e objetos foram
traduzidos do espanhol e do francês oficiais da 2K e conferidos com o inglês que está nos mapas. Em 58
pôsteres, o texto completo foi lido nas imagens da arte do jogo publicadas na BioShock Wiki em
inglês; nos outros, a legenda é o nome curto que a 2K deu ao pôster. Os vídeos que o jogo não legenda em inglês foram transcritos do áudio original.
Os arquivos da tradução são só texto do jogo. O único código é o INSTALAR.bat (com o instalar.ps1),
que faz o mesmo que a instalação manual abaixo; dá para abrir os dois no Bloco de Notas e conferir.

Feita para a versão da Steam, já com a atualização de dezembro de 2026. Na versão da Epic não foi
testada. Possivelmente funciona também no Mac, mas eu não tenho um para testar.

O BioShock 2 também tem tradução, em https://github.com/elderpbf/bioshock-2-remastered-ptbr


Duas opções
-----------

- Nomes originais: Big Daddy, Little Sister, Splicer...
- Nomes traduzidos: Paizão, Irmãzinha, Enxertado...

O resto do texto é igual nas duas.


Como instalar
-------------

O jeito fácil é fechar o jogo, dar dois cliques em INSTALAR.bat e escolher a opção. Ele acha o jogo na
Steam sozinho e copia os arquivos.

Para instalar na mão:

1. Na Steam, clique com o botão direito em BioShock: Legacy Edition > Gerenciar > Ver arquivos locais.
   A pasta do jogo continua se chamando BioShock Remastered.
2. Abra a pasta da opção que você quer (dentro deste zip).
3. Copie a pasta ContentBaked dela para a pasta do jogo que abriu no passo 1.
   Quando o Windows perguntar se quer substituir os arquivos, diga que sim.
4. Abra o jogo.

No Mac, o INSTALAR.bat não funciona, só a instalação na mão, e não arraste a pasta ContentBaked por cima
da outra: o Finder pode apagar o que havia nela. O jeito mais seguro é pelo Terminal, que junta as duas:

1. Ache a pasta ContentBaked do jogo. Se ela não aparecer em Ver arquivos locais, clique com o botão
   direito no aplicativo do jogo e escolha Mostrar Conteúdo do Pacote.
2. Abra o Terminal, digite ditto e um espaço.
3. Arraste para a janela do Terminal a pasta ContentBaked da opção que você quer e, depois, a pasta
   ContentBaked do jogo. Nessa ordem.
4. Aperte Enter e abra o jogo.

Depois de instalar, no jogo, vá em Opções e ligue "Legendas de diálogo" e "Legendas de arte"
(esta última mostra o texto das placas e dos pôsteres). Sem elas, quase nada aparece traduzido.

Para voltar ao inglês, na Steam, botão direito no jogo > Propriedades > Arquivos instalados >
Verificar integridade dos arquivos do jogo.

Se a Steam atualizar o jogo, ela pode trazer o inglês de volta. É só copiar de novo.


Aviso
-----

Tradução de fã, sem fins comerciais e sem ligação com a 2K, a Take-Two ou os desenvolvedores.
BioShock e as marcas relacionadas pertencem aos seus donos. Para usar, é preciso ter o jogo original.
Use por sua conta. Testei no meu PC e não me responsabilizo por nada que aconteça no seu.


Para quem quiser melhorar
-------------------------

Tudo o que gera o pacote está aqui. A tradução fica em work/clean/pt/NN.jsonl, uma linha por frase
({sid, pt}); o texto de origem de cada frase está em work/clean/batches/NN_*.jsonl, com o mesmo sid.
Para corrigir uma frase, edite o pt dela.

As regras e o glossário estão em clean/brief.md e clean/terms.tsv. Os nomes da opção "nomes originais" saem de
clean/names_en.py.

Para gerar o zip de novo (Python 3.10 ou mais novo):

1. Copie da pasta do jogo, antes de instalar a tradução:
   ContentBaked/pc/Localizedint.lbf e ContentBaked/pc/ConfigINI.IBF  ->  backup/stock-2026-12-10/
   ContentBaked/pc/BinkMovies/DC_*_INT.srt                          ->  backup/stock/BinkMovies/
2. python -P clean/validate.py      confere marcação e regras de cada lote
3. python -P clean/package.py       gera work/clean/dist/BioShock-Remastered-PTBR.zip

Não rode source.py, batches.py nem videos.py de novo: eles renumeram as frases e desalinham as
traduções. Eles ficam aqui para mostrar como a origem foi extraída.
