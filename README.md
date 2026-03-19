# slideshare-catcher

> Download qualquer apresentação do SlideShare e salve como PDF — direto do terminal.

Inspirado no [SlideGrubber](https://github.com/cballenar/slidegrubber) (arquivado em 2025),
reescrito do zero para funcionar com a estrutura HTML atual do SlideShare (Next.js / React).

---

## Índice

- [Requisitos](#requisitos)
- [Instalação rápida](#instalação-rápida)
- [Como usar](#como-usar)
  - [Linha de comando (recomendado)](#linha-de-comando-recomendado)
  - [Como biblioteca Python](#como-biblioteca-python)
- [Usuários de WSL (Windows)](#usuários-de-wsl-windows)
- [Referência de opções](#referência-de-opções)
- [Solução de problemas](#solução-de-problemas)
- [Diferenças em relação ao SlideGrubber original](#diferenças-em-relação-ao-slidegrubber-original)

---

## Requisitos

| Dependência | Versão mínima | Instalação |
|---|---|---|
| Python | 3.8+ | `sudo apt install python3` |
| pip | qualquer | `sudo apt install python3-pip` |
| requests | 2.28+ | via `requirements.txt` |
| beautifulsoup4 | 4.11+ | via `requirements.txt` |
| Pillow | 9.0+ | via `requirements.txt` |

> Não é necessário ImageMagick nem Wand.

---

## Instalação rápida

```bash
# 1. Clonar o repositório
git clone https://github.com/your-username/slideshare-dl.git
cd slideshare-dl

# 2. Instalar dependências
pip3 install -r requirements.txt

# 3. (Opcional) Instalar como pacote para usar de qualquer lugar
pip3 install .
```

---

## Como usar

### Linha de comando (recomendado)

#### Salvar no diretório atual (nome automático a partir do título)

```bash
python3 slideshare-dl.py https://pt.slideshare.net/slideshow/minha-apresentacao/12345678
```

#### Especificar caminho de saída

```bash
python3 slideshare-dl.py https://pt.slideshare.net/slideshow/minha-apresentacao/12345678 \
    -o ~/Downloads/minha-apresentacao.pdf
```

#### Copiar automaticamente para o Downloads do Windows (WSL)

```bash
python3 slideshare-dl.py https://pt.slideshare.net/slideshow/minha-apresentacao/12345678 \
    -o ~/Downloads/minha-apresentacao.pdf \
    --windows-user SeuUsuarioWindows
```

#### Baixar apenas os primeiros N slides

```bash
python3 slideshare-dl.py https://pt.slideshare.net/slideshow/minha-apresentacao/12345678 \
    --max-slides 10
```

#### Modo silencioso (sem logs)

```bash
python3 slideshare-dl.py https://pt.slideshare.net/slideshow/minha-apresentacao/12345678 \
    -o saida.pdf -q
```

---

### Como biblioteca Python

```python
from slideshare_dl import SlideShareDL

# Instanciar — já faz o parse da página
dl = SlideShareDL('https://pt.slideshare.net/slideshow/minha-apresentacao/12345678')

print(dl.title)   # Título da apresentação
print(dl.author)  # Autor

# Baixar todos os slides e salvar como PDF
pdf_path = dl.download()                          # salva no diretório atual
pdf_path = dl.download('/home/user/saida.pdf')    # caminho específico
pdf_path = dl.download(max_slides=5)              # só os 5 primeiros slides
```

---

## Usuários de WSL (Windows)

O disco `C:` do Windows é acessível em `/mnt/c/` dentro do WSL.
Você pode salvar o PDF diretamente na pasta Downloads do Windows:

```bash
# Opção A — flag --windows-user (copia automaticamente)
python3 slideshare-dl.py <url> -o ~/Downloads/saida.pdf --windows-user SeuUsuario

# Opção B — passar o caminho Windows diretamente como -o
python3 slideshare-dl.py <url> -o /mnt/c/Users/SeuUsuario/Downloads/saida.pdf
```

### Mapa de caminhos WSL ↔ Windows

| Destino | Caminho no WSL | Caminho no Windows |
|---|---|---|
| Home WSL | `/home/<user>/` | `\\wsl$\Ubuntu\home\<user>\` |
| Downloads WSL | `/home/<user>/Downloads/` | `\\wsl$\Ubuntu\home\<user>\Downloads\` |
| Downloads Windows | `/mnt/c/Users/<user>/Downloads/` | `C:\Users\<user>\Downloads\` |
| Desktop Windows | `/mnt/c/Users/<user>/Desktop/` | `C:\Users\<user>\Desktop\` |

---

## Referência de opções

```
usage: slideshare-dl [-h] [-o OUTPUT] [--windows-user USERNAME]
                     [--max-slides N] [-q]
                     url

positional arguments:
  url                   URL completa da apresentação no SlideShare

options:
  -h, --help            Exibe esta ajuda
  -o OUTPUT, --output OUTPUT
                        Caminho do PDF de saída (padrão: <titulo>.pdf no
                        diretório atual)
  --windows-user USERNAME
                        Copia o PDF para C:\Users\USERNAME\Downloads\ após
                        salvar (WSL)
  --max-slides N        Baixa no máximo N slides (padrão: todos)
  -q, --quiet           Suprime mensagens de progresso
```

---

## Solução de problemas

| Erro | Causa | Solução |
|---|---|---|
| `Could not detect slide image pattern` | A apresentação é privada ou o SlideShare mudou a estrutura | Verifique se a URL está correta e a apresentação é pública |
| `requests.exceptions.HTTPError: 403` | O SlideShare bloqueou o User-Agent | Atualize o `HEADERS` em `downloader.py` com um User-Agent mais recente |
| `FileNotFoundError` no output | Pasta de destino não existe | Crie com `mkdir -p <pasta>` ou passe um caminho válido |
| `ModuleNotFoundError: PIL` | Pillow não instalado | `pip3 install Pillow` |
| `ModuleNotFoundError: bs4` | BeautifulSoup não instalado | `pip3 install beautifulsoup4` |
| PDF gerado vazio / 0 bytes | Nenhum slide foi baixado | Verifique sua conexão e tente novamente |

---

## Diferenças em relação ao SlideGrubber original

| | SlideGrubber (arquivado) | slideshare-dl |
|---|---|---|
| Python | 2 (requer `2to3`) | 3.8+ nativo |
| Parsing HTML | CSS classes antigas (`slideshow-info`) | `__NEXT_DATA__` JSON + fallbacks |
| Conversão de imagens | Wand / ImageMagick | Pillow (sem dependências nativas) |
| Slides dinâmicos | ❌ Não suportado | ✅ Detecta padrão de URL automaticamente |
| CLI | ❌ Apenas API Python | ✅ Linha de comando completa |
| Cópia para Windows (WSL) | Manual | ✅ Flag `--windows-user` |

---

## Licença

MIT
