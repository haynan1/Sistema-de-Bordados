# Visualizador PES

Aplicativo desktop em Python para visualizar arquivos de bordado `.PES` com dois modos de renderização, navegação interativa e miniaturas de arquivos da pasta.

## Descrição curta para o GitHub

Visualizador desktop de arquivos `.PES` com miniaturas, modo técnico, modo bordado, zoom, rotação e integração com Linux.

## Recursos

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
- Script para gerar `.AppImage`
- Script para gerar pacote `.deb`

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

## Como executar

Com a `venv` ativada:

```bash
python file.py
```

Ou sem ativar a `venv`:

```bash
./venv/bin/python file.py
```

Também é possível abrir um arquivo direto por argumento:

```bash
./venv/bin/python file.py /caminho/para/arquivo.pes
```

Depois da instalação desktop, o app também pode ser aberto por:

```bash
$HOME/.local/bin/visualizador-pes
```

## Como usar

### Abrir um arquivo `.PES`

1. Clique em `Abrir .PES`
2. Selecione o arquivo desejado

### Abrir uma pasta com miniaturas

1. Clique em `Abrir pasta .PES`
2. Escolha uma pasta que contenha arquivos `.PES`
3. Clique em qualquer miniatura na lateral para abrir o arquivo

### Navegação

- Roda do mouse: zoom
- Clique esquerdo + arrastar: mover o bordado
- Controle de rotação: gira a visualização
- `Resetar visualização`: volta rotação, zoom e posição ao padrão
- `Tela cheia` ou `F11`: alterna tela cheia

## Modos de renderização

### Pontilhado

Modo técnico para inspeção da trajetória de costura:

- mostra cada ponto individualmente
- conecta pontos com linhas finas
- exibe `jump stitches`
- facilita debug visual do arquivo

### Bordado

Modo visual mais próximo do resultado final:

- usa traços mais espessos
- oculta jumps
- aplica sobreposição visual leve para sugerir volume do fio
- prioriza leitura estética do bordado

## App desktop no Linux

Se você rodar:

```bash
./install.sh
```

ou:

```bash
./scripts/install_desktop.sh
```

serão criados:

- launcher em `~/.local/share/applications/visualizador-pes.desktop`
- comando em `~/.local/bin/visualizador-pes`
- ícone em `~/.local/share/icons/hicolor/scalable/apps/visualizador-pes.svg`
- atalho na área de trabalho
- associação para arquivos `.PES`

## Gerar AppImage

Para criar um pacote portátil `.AppImage`:

```bash
./scripts/build_appimage.sh
```

Saída esperada:

```text
dist/VisualizadorPES-x86_64.AppImage
```

## Gerar pacote .deb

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

## Possíveis problemas

### O atalho do desktop não abre

Se o ambiente gráfico estiver usando cache antigo:

1. faça logout/login
2. ou reinicie o gerenciador de arquivos
3. ou execute novamente:

```bash
./scripts/install_desktop.sh
```

### Erro ao importar `PySide6`

Garanta que a execução está usando a `venv` correta:

```bash
./venv/bin/python file.py
```

### O build da AppImage falha

Verifique se há internet disponível para baixar o `appimagetool` na primeira execução do script.

### O build do .deb demora

O empacotamento inclui o runtime do aplicativo e bibliotecas Qt, então o pacote final pode ficar grande e levar algum tempo para ser montado.

### VS Code mostra imports sublinhados

Selecione o interpretador da `venv` no VS Code.

O projeto já inclui configuração de workspace em `.vscode/settings.json` para ajudar nessa detecção.

## Autor

- GitHub: [haynan1](https://github.com/haynan1)

## Roadmap sugerido

- geração de miniaturas em background para pastas grandes
- melhoria do empacotamento para releases automatizadas
- suporte a mais formatos de bordado
- exportação de preview como imagem
- controles de zoom focados no cursor

## Licença

Este projeto está licenciado sob a licença [MIT](./LICENSE).
