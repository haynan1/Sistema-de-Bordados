# Visualizador PES

[![Python](https://img.shields.io/badge/Python-3.13-blue.svg)](https://www.python.org/)
[![PySide6](https://img.shields.io/badge/GUI-PySide6-41CD52.svg)](https://doc.qt.io/qtforpython-6/)
[![Platform](https://img.shields.io/badge/Platform-Linux-lightgrey.svg)](#)
[![License: MIT](https://img.shields.io/badge/License-MIT-yellow.svg)](./LICENSE)

Aplicativo desktop em Python para visualizar arquivos de bordado `.PES` com miniaturas, modo técnico, modo bordado, zoom, rotação e integração com Linux.

## Descrição curta para o GitHub

Visualizador desktop de arquivos `.PES` com miniaturas, modo técnico, modo bordado, zoom, rotação e integração com Linux.

## Instalação para iniciantes

Se você quer apenas instalar e usar no Linux, rode estes 3 comandos:

```bash
git clone https://github.com/haynan1/Sistema-de-Bordados.git
cd Sistema-de-Bordados
./install.sh
```

Depois disso, abra o app:

- pelo menu de aplicativos
- pelo atalho da área de trabalho
- ou com:

```bash
$HOME/.local/bin/visualizador-pes
```

## O que o aplicativo faz

O `Visualizador PES` permite:

- abrir arquivos `.PES`
- visualizar o bordado em dois modos
- ver miniaturas dos arquivos `.PES` de uma pasta
- usar zoom
- arrastar para mover o bordado
- rotacionar a visualização
- resetar a visualização
- usar tela cheia
- instalar como app desktop no Linux
- abrir arquivos `.PES` pelo sistema
- exibir miniaturas `.PES` no gerenciador de arquivos do Linux após a instalação desktop
- gerar versões `.deb` e `.AppImage`

## Recursos principais

- Abertura de arquivos `.PES`
- Dois modos de visualização:
  - `Pontilhado`: mostra o caminho técnico da máquina, pontos individuais, linhas finas e `jump stitches`
  - `Bordado`: simula o resultado costurado com traços mais espessos e aparência contínua
- Miniaturas de arquivos `.PES` na lateral, sem precisar abrir cada arquivo manualmente
- Zoom com a roda do mouse
- Arrastar para mover o bordado
- Rotação da visualização
- Botão para resetar a visualização
- Botão e atalho `F11` para tela cheia
- Integração desktop no Linux com atalho, ícone e associação de arquivos `.PES`
- Geração de miniaturas `.PES` no sistema de arquivos Linux via thumbnailer local
- Script para gerar `.AppImage`
- Script para gerar pacote `.deb`

## Screenshots

Adicione imagens reais do aplicativo nesta pasta quando quiser enriquecer o repositório:

```text
assets/screenshots/
```

Sugestão de nomes:

- `assets/screenshots/tela-inicial.png`
- `assets/screenshots/miniaturas.png`
- `assets/screenshots/modo-pontilhado.png`
- `assets/screenshots/modo-bordado.png`

Modelo pronto para usar no GitHub:

```md
![Tela inicial](assets/screenshots/tela-inicial.png)
![Miniaturas](assets/screenshots/miniaturas.png)
![Modo pontilhado](assets/screenshots/modo-pontilhado.png)
![Modo bordado](assets/screenshots/modo-bordado.png)
```

Se os arquivos já existirem no futuro, você pode descomentar ou colar algo assim:

<!--
## Preview

![Tela inicial](assets/screenshots/tela-inicial.png)
![Miniaturas](assets/screenshots/miniaturas.png)
![Modo pontilhado](assets/screenshots/modo-pontilhado.png)
![Modo bordado](assets/screenshots/modo-bordado.png)
-->

## Tecnologias

- Python 3.13
- [PySide6](https://doc.qt.io/qtforpython-6/)
- [pyembroidery](https://github.com/EmbroidePy/pyembroidery)
- [PyInstaller](https://pyinstaller.org/)

## Estrutura do projeto

```text
.
├── assets/
│   └── pes-viewer.svg
├── debian/
│   ├── control
│   ├── postinst
│   └── postrm
├── desktop/
│   ├── pes-viewer.desktop
│   └── pes-viewer-mime.xml
├── renderer/
│   ├── __init__.py
│   ├── base_renderer.py
│   ├── dotted_renderer.py
│   └── realistic_renderer.py
├── scripts/
│   ├── build_appimage.sh
│   ├── build_deb.sh
│   ├── install_desktop.sh
│   └── run_pes_viewer.sh
├── file.py
├── install.sh
├── LICENSE
└── requirements.txt
```

## Formas de usar

Você pode usar o aplicativo de 4 formas:

### 1. Pelo código Python
Bom para desenvolvimento e testes.

### 2. Como app desktop no Linux
Bom para uso normal no computador.

### 3. Como pacote `.deb`
Bom para instalar como programa no sistema.

### 4. Como `.AppImage`
Bom para usar sem instalação tradicional.

## Instalação rápida

Se você quer instalar tudo e já criar o app desktop no Linux, rode:

```bash
git clone https://github.com/haynan1/Sistema-de-Bordados.git
cd Sistema-de-Bordados
./install.sh
```

Esse script:

- cria a `venv` se necessário
- instala as dependências
- registra o aplicativo no desktop Linux
- cria atalho na área de trabalho
- registra ícone e associação de `.PES`

## Instalação manual

### 1. Clonar o projeto

```bash
git clone https://github.com/haynan1/Sistema-de-Bordados.git
cd Sistema-de-Bordados
```

### 2. Criar e ativar a virtualenv

```bash
python3 -m venv venv
source venv/bin/activate
```

### 3. Instalar as dependências

```bash
pip install -r requirements.txt
```

### 4. Instalar integração desktop no Linux

```bash
./scripts/install_desktop.sh
```

## Como abrir o aplicativo

### Pelo Python

Com a `venv` ativada:

```bash
python file.py
```

Sem ativar a `venv`:

```bash
./venv/bin/python file.py
```

Abrindo um arquivo direto:

```bash
./venv/bin/python file.py /caminho/para/arquivo.pes
```

### Pelo app desktop

Depois da instalação desktop:

- abra pelo menu de aplicativos
- abra pelo atalho da área de trabalho
- ou use:

```bash
$HOME/.local/bin/visualizador-pes
```

## Instalar pelo pacote `.deb`

Se você gerou ou recebeu o arquivo:

```text
dist/visualizador-pes_1.0.0_amd64.deb
```

instale com:

```bash
sudo apt install ./dist/visualizador-pes_1.0.0_amd64.deb
```

Depois disso, o app ficará instalado no sistema.

Para remover:

```bash
sudo apt remove visualizador-pes
```

## Usar pela `.AppImage`

Se você gerou ou recebeu o arquivo:

```text
dist/VisualizadorPES-x86_64.AppImage
```

rode:

```bash
chmod +x ./dist/VisualizadorPES-x86_64.AppImage
./dist/VisualizadorPES-x86_64.AppImage
```

## Recursos da interface

### Abrir arquivo `.PES`

Botão:

- `Abrir .PES`

Função:

- abre um arquivo de bordado específico

### Abrir pasta com arquivos `.PES`

Botão:

- `Abrir pasta .PES`

Função:

- carrega todos os arquivos `.PES` da pasta
- mostra miniaturas na lateral
- permite clicar para trocar rapidamente entre arquivos

### Miniaturas laterais

Função:

- mostra preview dos arquivos da pasta
- evita abrir um por um no modo principal
- ajuda a localizar o desenho certo

### Modo `Pontilhado`

Modo técnico para análise do bordado.

Mostra:

- pontos individuais
- linhas entre pontos
- saltos (`jump stitches`)
- caminho técnico da máquina

Ideal para:

- debug
- inspeção técnica
- entender costura e trajetórias

### Modo `Bordado`

Modo visual para simular o resultado final.

Mostra:

- linha mais espessa
- aparência contínua
- visual mais próximo do fio bordado
- jumps ocultos

Ideal para:

- visualização estética
- conferência do resultado final

### Zoom

Comando:

- roda do mouse

Função:

- aproxima ou afasta a visualização

### Arrastar para mover

Comando:

- clique esquerdo + arrastar

Função:

- move o bordado na tela

### Rotação

Controles:

- campo de rotação em graus
- botões `Girar -90°` e `Girar +90°`

Função:

- gira o bordado para melhor análise

### Resetar visualização

Botão:

- `Resetar visualização`

Função:

- volta tudo ao padrão:
  - rotação `0`
  - zoom `1.0`
  - posição central

### Tela cheia

Botão:

- `Tela cheia`

Atalho:

- `F11`

Função:

- amplia a área de visualização
- melhora a análise de arquivos grandes

## Como testar manualmente

Depois de abrir o app, faça estes testes:

### Teste básico

1. clique em `Abrir .PES`
2. selecione um arquivo `.pes`
3. veja se o desenho aparece

### Teste de navegação

1. use a roda do mouse
2. arraste com clique esquerdo
3. clique em `Resetar visualização`

### Teste de rotação

1. altere o valor da rotação
2. use `Girar -90°`
3. use `Girar +90°`

### Teste de modos

1. selecione `Pontilhado`
2. selecione `Bordado`
3. compare os dois modos

### Teste de miniaturas

1. clique em `Abrir pasta .PES`
2. escolha uma pasta com vários arquivos
3. clique nas miniaturas da lateral

### Teste de tela cheia

1. clique em `Tela cheia`
2. pressione `F11`

## Gerar AppImage

Para criar um pacote portátil `.AppImage`:

```bash
./scripts/build_appimage.sh
```

Saída esperada:

```text
dist/VisualizadorPES-x86_64.AppImage
```

## Gerar pacote `.deb`

Para criar um pacote instalável Debian/Ubuntu:

```bash
./scripts/build_deb.sh
```

Saída esperada:

```text
dist/visualizador-pes_1.0.0_amd64.deb
```

Para instalar o pacote:

```bash
sudo apt install ./dist/visualizador-pes_1.0.0_amd64.deb
```

Esse pacote instala o aplicativo em `/opt/visualizador-pes`, cria o launcher em `/usr/bin/visualizador-pes` e registra o `.desktop`, ícone e MIME no sistema.

## Problemas comuns

### O app não abre pelo atalho

Tente:

```bash
./scripts/install_desktop.sh
```

Se necessário:

- faça logout/login
- reabra o gerenciador de arquivos

### Erro ao importar `PySide6`

Use:

```bash
./venv/bin/python file.py
```

### O editor mostra erro de import

Selecione a `venv` do projeto no editor.

### A `.AppImage` não abre

Garanta permissão:

```bash
chmod +x ./dist/VisualizadorPES-x86_64.AppImage
```

### O `.deb` não instala

Use:

```bash
sudo apt install ./dist/visualizador-pes_1.0.0_amd64.deb
```

### O build do `.deb` demora

O empacotamento inclui o runtime do aplicativo e bibliotecas Qt, então o pacote final pode ficar grande e levar algum tempo para ser montado.

## Melhor forma de uso para cada perfil

### Usuário comum

Use:

- `.deb`
- ou `.AppImage`

### Usuário Linux que quer integração no desktop

Use:

- `./install.sh`

### Desenvolvedor

Use:

- `python file.py`
- ou rode direto pela `venv`

## Autor

- GitHub: [haynan1](https://github.com/haynan1)

## Licença

Este projeto está licenciado sob a licença [MIT](./LICENSE).
