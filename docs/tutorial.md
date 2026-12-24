# Tutorial completo — Miranda QR Guard

Por **Allan Miranda (Mirandadeveloper)**, Magé, RJ, Brasil. Versão **0.2.2**.

## O que é

O Miranda QR Guard é uma ferramenta local e offline para conferir o conteúdo
de um QR code **antes** de abrir. Você cola o texto ou link que a câmera
mostra, sem tocar em "abrir", e recebe:

- nota de risco de 0 a 100;
- evidências em linguagem simples, explicando cada sinal encontrado;
- as partes decodificadas do conteúdo (domínio, caminho, parâmetros e,
  quando for Pix copia e cola ou QR de Wi-Fi, os campos internos);
- uma lista do que fazer em seguida;
- histórico local das análises e gráfico de risco;
- auditoria da sua própria pegada digital, só com seu consentimento.

O link analisado **nunca é aberto, acessado ou baixado**. Nada sai do seu
computador: o sistema roda só em `127.0.0.1` (o seu próprio PC) e não tem
dependências externas.

## Para quem serve

- Quem recebe QR de Pix, boleto, entrega, Wi-Fi ou "suporte" e quer conferir
  antes de pagar ou entrar.
- Quem atende clientes e quer mostrar, na tela, por que um QR é suspeito.
- Quem quer revisar onde o próprio username aparece publicamente.

## Instalação no Windows, passo a passo

1. Baixe o ZIP do projeto (botão **Code → Download ZIP** no GitHub ou o
   arquivo da release).
2. Clique com o botão direito no ZIP e escolha **Extrair tudo**. Não rode
   de dentro do ZIP.
3. Abra a pasta extraída. Se houver uma pasta dentro de outra com o mesmo
   nome, entre na pasta de dentro, onde está o arquivo `INICIAR.bat`.
4. Dê dois cliques em **`INICIAR.bat`**.
   - Se o PC já tiver Python 3.10 ou mais novo, ele abre direto.
   - Se não tiver, o iniciador instala o Python 3.12 oficial (primeiro pelo
     `winget`, depois pelo instalador do python.org). Isso precisa de
     internet e o Windows pode pedir sua confirmação (UAC): clique em **Sim**
     só se a janela for do instalador oficial do Python.
5. O navegador abre em `http://127.0.0.1:8771/`. Esse endereço é o seu
   próprio computador, não é um site da internet.
6. Para fechar, feche a janela preta do iniciador (ou aperte `Ctrl+C` nela).
   Para usar de novo, dois cliques no `INICIAR.bat`.

### Se o Windows bloquear o INICIAR.bat

Downloads da internet podem vir marcados e o Controle de Aplicativo
Inteligente pode bloquear o arquivo. Faça assim:

1. Clique com o botão direito em `INICIAR.bat` → **Propriedades**.
2. Se aparecer a opção **Desbloquear**, marque, clique em **Aplicar** e
   depois em **OK**.
3. Dê dois cliques de novo.

Nunca desligue o Controle de Aplicativo Inteligente nem o antivírus só para
rodar este programa. Se não houver a opção Desbloquear, abra o Prompt de
Comando dentro da pasta e rode `INICIAR.bat` por lá, ou use o modo manual
abaixo.

### Instalação manual (qualquer sistema)

Requer Python 3.10 ou mais novo. Sem bibliotecas externas.

```sh
python -m miranda_qr_guard serve
```

Depois abra `http://127.0.0.1:8771/` no navegador. No Windows, se `python`
abrir a Microsoft Store, use `py -3 -m miranda_qr_guard serve`. Nunca use
`python3` no Windows: ele costuma cair no atalho da loja.

## Como usar: analisar um QR

1. Aponte a câmera do celular para o QR, mas **não toque em abrir**. A
   maioria dos celulares mostra o endereço antes: copie esse texto. Se o
   celular abrir direto sem mostrar, use um leitor de QR que mostre o
   conteúdo primeiro.
2. No Miranda QR Guard, cole o texto no campo principal e clique em
   analisar.
3. Leia a nota de risco e, principalmente, as evidências:
   - **0 a 29, baixo**: poucos sinais, mas não é garantia de segurança.
   - **30 a 59, atenção**: há sinais que merecem conferência manual.
   - **60 a 100, alto risco**: não pague, não faça login, não baixe nada.
4. Siga a lista "o que fazer" da tela. Para banco, Pix e governo, feche
   tudo e abra você mesmo o app oficial, digitando o endereço ou usando o
   app já instalado.
5. Se precisar mostrar para alguém, use **copiar resumo**: ele monta um
   texto com a nota e as evidências, sem abrir o link.

### O que ele detecta

- Marca conhecida (banco, Pix, governo, rede social) citada fora do domínio
  oficial, por exemplo `banco-exemplo-seguro.com` no lugar do domínio real.
- Endereço IP no lugar do nome do site.
- Punycode (`xn--`) e letras de alfabetos misturados que imitam letras
  normais.
- Encurtador de link, que esconde o destino final.
- Truque do `@`: o que vem antes do `@` é enfeite, o destino real é o que
  vem depois.
- Isca de login, senha, Pix ou "atualização urgente".
- Download direto de aplicativo ou programa (`.apk`, `.exe` e parecidos).
- Porta incomum, parâmetro de redirecionamento e esquemas perigosos como
  `javascript:` e `data:`.
- QR de Wi-Fi: mostra rede e se a senha está exposta no próprio QR.
- Pix copia e cola: decodifica recebedor e valor para você conferir antes
  de pagar. Confira se o nome do recebedor é quem você espera.

### Exemplos para testar (fictícios, seguros)

Cole cada um e veja a nota subir conforme os sinais:

```text
https://www.exemplo.com.br/pagina
https://bit.ly/exemplo
http://192.168.0.1/login
https://banco-seguro-exemplo.com/pix/atualizar-senha
https://site-real.com.br@destino-escondido.example/entrar
```

Também dá para testar pela linha de comando:

```sh
python -m miranda_qr_guard analyze "https://bit.ly/exemplo"
python -m miranda_qr_guard analyze "https://bit.ly/exemplo" --json
```

## Como usar: auditoria da sua pegada digital

Esta parte confere onde o **seu** username aparece publicamente.

1. Na seção de pegada digital, digite o seu username (sem `@`).
2. Marque a confirmação de que o username é seu ou você tem autorização.
   Sem essa marcação, o sistema recusa: ele não foi feito para rastrear
   outras pessoas.
3. Ele gera links públicos de perfil e busca em 18 plataformas. Quem abre
   cada link e confere é você, um por um.
4. Use o checklist de exposição: contas antigas esquecidas, foto e nome
   repetidos, localização e rotina, telefone e e-mail públicos, privacidade,
   senha única e verificação em duas etapas, vazamentos conhecidos,
   imitadores, documentos em fotos e links da bio.

Pela linha de comando:

```sh
python -m miranda_qr_guard footprint seuusername --consent
python -m miranda_qr_guard footprint seuusername --consent --json
```

Limites desta parte: não faz scraping, não acessa as plataformas por você,
não tenta login e não rastreia terceiros. Um link gerado **não prova** que
aquela conta é sua: pode ser outra pessoa com o mesmo nome. Números de
documento são recusados como username.

## Histórico e privacidade

- As análises ficam em `.miranda-qr-guard/history.json`, dentro da pasta do
  programa, no seu computador.
- Dá para exportar o histórico em JSON e limpar quando quiser, pela tela.
- Nada é enviado para servidor nenhum. Sem conta, sem cadastro, sem chave.

## Limites honestos

- A análise é offline e por sinais (heurística). Como o destino nunca é
  acessado, o programa não vê onde um encurtador termina de verdade nem se
  a página mudou depois que o QR foi impresso.
- Nota baixa **não garante** segurança. Um golpe bem feito pode ter poucos
  sinais. Na dúvida, confirme por outro canal: ligue para o número oficial,
  abra o app oficial, pergunte pessoalmente.
- A câmera dentro do programa ainda não existe: hoje você cola o texto que
  o leitor mostra. É o próximo passo planejado.
- Ele não substitui antivírus, verificação em duas etapas nem bom senso.

## Perguntas frequentes

**Precisa de internet?**
Só na primeira instalação, se faltar o Python. Depois, tudo roda offline.

**Ele abre o link suspeito para testar?**
Não. Nunca. Essa é a regra central do programa.

**Funciona no celular?**
Ele foi feito para rodar no computador. No celular, use a câmera só para
ler e copiar o texto do QR, e analise no PC.

**A nota deu baixa, posso pagar tranquilo?**
Não só pela nota. Confira recebedor e valor no app do banco antes de
confirmar qualquer Pix.

**Posso analisar o username de outra pessoa?**
Não. A auditoria exige seu consentimento de que o username é seu ou
autorizado, e só gera links para conferência manual.

**Como atualizo?**
Baixe a versão nova, extraia em outra pasta e rode o `INICIAR.bat`. A
versão aparece na tela e no comando `python -m miranda_qr_guard --version`.
O histórico de mudanças está no `CHANGELOG.md`.

**Deu erro ao abrir. E agora?**
Confira se extraiu o ZIP por completo, se está na pasta certa (a que tem o
`INICIAR.bat`) e se nenhum outro programa está usando a porta 8771. No
Windows, tente `py -3 -m miranda_qr_guard serve` no Prompt de Comando
dentro da pasta e leia a mensagem de erro com calma.

## Desenvolvimento

```sh
python -m unittest discover -s tests -v
```

Licença MIT. Autor: Allan Miranda (Mirandadeveloper), Magé, RJ, Brasil.
