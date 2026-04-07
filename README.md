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

## Tecnologias

- Python 3.13
- [PySide6](https://doc.qt.io/qtforpython-6/)
- [pyembroidery](https://github.com/EmbroidePy/pyembroidery)

## Estrutura do projeto

```text
.
├── assets/
│   └── pes-viewer.svg
├── desktop/
│   ├── pes-viewer.desktop
│   └── pes-viewer-mime.xml
├── renderer/
│   ├── __init__.py
│   ├── base_renderer.py
│   ├── dotted_renderer.py
│   └── realistic_renderer.py
├── scripts/
│   ├── install_desktop.sh
│   └── run_pes_viewer.sh
├── file.py
├── LICENSE
└── requirements.txt
```

## Instalação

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

## Integração desktop no Linux

O projeto inclui um instalador para criar:

- entrada no menu de aplicativos
- atalho na área de trabalho
- ícone do aplicativo
- associação de arquivos `.PES`

Execute:

```bash
./scripts/install_desktop.sh
```

Depois disso, o app pode aparecer como `Visualizador PES` no sistema.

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

### VS Code mostra imports sublinhados

Selecione o interpretador da `venv` no VS Code.

O projeto já inclui configuração de workspace em `.vscode/settings.json` para ajudar nessa detecção.

## Autor

- GitHub: [haynan1](https://github.com/haynan1)

## Roadmap sugerido

- geração de miniaturas em background para pastas grandes
- empacotamento em `AppImage`
- suporte a mais formatos de bordado
- exportação de preview como imagem
- controles de zoom focados no cursor

## Licença

Este projeto está licenciado sob a licença [MIT](./LICENSE).
