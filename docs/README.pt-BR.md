<div align="center">

# Media Player

**Um player MPRIS para a área de trabalho do Dux Shell.**

Um widget de área de trabalho para o [Dux Shell](https://github.com/duxlabs-dev/dux-shell)
(DMS, antigo DankMaterialShell) com capa do álbum giratória, controles de
reprodução, barra de progresso, fundos animados e um layout que se adapta a
qualquer tamanho.

[![Versão](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fplugin.json&query=%24.version&label=vers%C3%A3o&color=8B5CF6)](../CHANGELOG.md)
[![Dux Shell](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fplugin.json&query=%24.requires_dms&label=Dux%20Shell&color=7C3AED)](./installation.md#requirements)
[![CI](https://github.com/bernardopg/mediaPlayer/actions/workflows/ci.yml/badge.svg)](https://github.com/bernardopg/mediaPlayer/actions/workflows/ci.yml)
[![Security](https://github.com/bernardopg/mediaPlayer/actions/workflows/security.yml/badge.svg)](https://github.com/bernardopg/mediaPlayer/actions/workflows/security.yml)
[![Cobertura dos scripts](https://img.shields.io/badge/dynamic/json?url=https%3A%2F%2Fraw.githubusercontent.com%2Fbernardopg%2FmediaPlayer%2Fmain%2Fdocs%2Fbadges.json&query=%24.coverage&label=cobertura%20dos%20scripts&suffix=%25&color=22C55E)](./development-gates.md#statement-coverage)
[![OpenSSF Scorecard](https://api.scorecard.dev/projects/github.com/bernardopg/mediaPlayer/badge)](https://scorecard.dev/viewer/?uri=github.com/bernardopg/mediaPlayer)
[![Licença](https://img.shields.io/github/license/bernardopg/mediaPlayer?label=licen%C3%A7a&color=64748B)](../LICENSE)

[**Instalar**](#-início-rápido) · [**Configurações**](#-configurações) · [**Documentação**](#-documentação) · [**Solução de problemas**](./troubleshooting.md) · [**Apoie**](#-apoie-o-projeto) · [English](../README.md)

<br />

<img src="../assets/screenshot.png" alt="Widget Media Player com a capa redonda, o título da faixa, os botões de reprodução e a barra de progresso" width="720" />

</div>

## 🚀 Recursos

O widget acompanha o player que o Dux Shell considera ativo (Spotify, mpv, VLC,
Firefox, Chromium ou qualquer outro compatível com MPRIS) e se esconde quando
nada está tocando.

- **Usa os serviços de mídia do shell.** O player ativo, os dados da faixa, a
  capa e a posição vêm do Dux Shell, então o widget mostra o mesmo que a barra e
  o painel. O plugin não inicia processos nem faz requisições de rede. Quem
  baixa e guarda as capas remotas é o shell.
- **Cabe em qualquer tamanho.** Um cartão baixo vira uma faixa, um largo põe a capa ao
  lado dos controles e um alto põe a capa em cima. Textos e botões crescem com o
  cartão.
- **Cinco fundos animados.** Ondas, ondulações, bolhas, aurora e um espectro que
  acompanha o som.
- **Não trabalha à toa.** As animações param quando a reprodução para, quando uma
  janela cobre o widget, quando ele está oculto e quando a opção *Reduzir movimento*
  está ligada.
- **Controles nativos.** Os botões e a barra de progresso são componentes do Dux
  Shell, com as cores do tema e nomes acessíveis. Um botão fica desativado
  quando o player não oferece aquela ação. *Anterior* volta ao começo da faixa
  depois dos primeiros 8 segundos.
- **Faixas longas.** A partir de uma hora, os tempos aparecem como `h:mm:ss`, e o
  tempo decorrido acompanha a barra enquanto você a arrasta.
- **Dois idiomas.** Inglês e português do Brasil.

## 🖼 Galeria

### Layouts

O layout acompanha o tamanho do cartão. Redimensione o widget e ele escolhe um.

| Alto | Largo e baixo |
| :---: | :---: |
| <img src="../assets/tall.png" alt="Widget alto com a capa acima dos controles" width="300" /> | <img src="../assets/screenshot.png" alt="Widget largo com a capa ao lado dos controles" width="420" /><br /><br /><img src="../assets/strip.png" alt="Widget baixo com o título e os botões na mesma linha" width="420" /> |

### Fundos animados

Escolha um em *Estilo do fundo*. As imagens acima mostram *Ondas*, o padrão.

| Espectro | Ondulações |
| :---: | :---: |
| <img src="../assets/spectrum.png" alt="Widget com barras de som na parte de baixo" width="420" /> | <img src="../assets/ripples.png" alt="Widget com anéis que se espalham a partir da capa" width="420" /> |
| **Bolhas** | **Aurora** |
| <img src="../assets/bubbles.png" alt="Widget com bolhas que sobem atrás dos controles" width="420" /> | <img src="../assets/aurora.png" alt="Widget com luzes suaves atrás dos controles" width="420" /> |

### Outros visuais

| Fundo com a capa do álbum | Tema claro |
| :---: | :---: |
| <img src="../assets/backdrop.png" alt="Widget sobre uma cópia desfocada da capa" width="420" /> | <img src="../assets/light.png" alt="Widget no tema claro" width="420" /> |

| Visível mesmo sem mídia |
| :---: |
| <img src="../assets/idle.png" alt="Widget com o texto No media playing" width="420" /> |

### Página de configurações

<div align="center">

<img src="../assets/settings.pt-BR.png" alt="Página de configurações com as seções Aparência, Movimento e Comportamento" width="560" />

</div>

As cores, o raio dos cantos e a fonte vêm do seu tema do Dux Shell. A faixa e a capa
foram inventadas para estas imagens.

## ⚡ Início rápido

> [!IMPORTANT]
> O Media Player 2.x exige o **Dux Shell 2.0.0 ou mais recente**.

**1. Instale** pelo registro de plugins do Dux Shell:

```sh
dms plugins install mediaPlayer
```

Ou abra **Configurações → Plugins → Navegar** e procure por *Media Player*.

O Dux Shell carrega sozinho os plugins de área de trabalho, então não é preciso
ativar nada.

**2. Adicione o widget** em **Configurações → Widgets de desktop → Adicionar
widget** e coloque algo para tocar.

Para instalar por git ou por arquivo de versão, atualizar e remover, veja
[Instalação](./installation.md) (em inglês).

## 🎛 Configurações

| Configuração | Padrão | O que faz |
| --- | --- | --- |
| Opacidade do fundo | 80% | Opacidade do cartão atrás do player. |
| Opacidade da borda | 100% | Opacidade da moldura da capa. O contorno do cartão acompanha, mais fraco. |
| Girar capa do álbum | Ligado | Gira a capa durante a reprodução. |
| Fundo animado | Ligado | Uma animação atrás dos controles durante a reprodução. |
| Estilo do fundo | Ondas | Ondas, espectro, ondulações, bolhas ou aurora. |
| Pausar atrás de janelas | Ligado | Para as animações enquanto uma janela cobre o widget. |
| Fundo com a capa do álbum | Desligado | Uma cópia desfocada da capa atrás do player. |
| Ocultar quando ocioso | Ligado | Oculta o widget quando nenhuma mídia está tocando. Desligado, mostra "Nenhuma mídia tocando". |

Cada widget na área de trabalho guarda suas próprias configurações. As chaves,
os limites e as opções do shell que afetam o widget estão em
[Configuração](./configuration.md) (em inglês).

## 🧩 Requisitos

- Dux Shell **2.0.0** ou mais recente.
- Um player de mídia que publique MPRIS no barramento da sessão.

O estilo *Espectro* acompanha o som quando o
[cava](https://github.com/karlstav/cava) está instalado. Não há outras dependências. Se você vem da versão 1.x, veja
[Upgrading from 1.x](./installation.md#upgrading-from-1x) (em inglês).

## 📚 Documentação

Os guias abaixo estão em inglês.

| | |
| --- | --- |
| [Instalação](./installation.md) | Registro, git, arquivo de versão, atualização e remoção |
| [Configuração](./configuration.md) | Todas as opções do widget e as do shell que o afetam |
| [Solução de problemas](./troubleshooting.md) | Widget invisível, capa ausente, botões desativados |
| [Arquitetura](./architecture.md) | Arquivos, fluxo de dados e regras de animação |
| [Como contribuir](../CONTRIBUTING.md) | Preparação, regras, assinatura e revisão |
| [Verificações de desenvolvimento](./development-gates.md) | Testes locais e o que o CI executa |
| [Regras do repositório](./repository-rules.md) | Regras da branch, das tags e do changelog |
| [Roteiro de lançamento](./release-checklist.md) | Como uma versão é publicada |
| [Governança](../GOVERNANCE.md) | Papéis, decisões e continuidade |
| [Política de segurança](../.github/SECURITY.md) | Como relatar uma falha e verificar uma versão |
| [Código de conduta](../CODE_OF_CONDUCT.md) | Contributor Covenant 2.1 |
| [Changelog](../CHANGELOG.md) | Histórico de versões |

Algo não funciona? Comece por [Solução de problemas](./troubleshooting.md) e
depois [abra uma issue](https://github.com/bernardopg/mediaPlayer/issues/new/choose).

## 💜 Apoie o projeto

O [diretório de plugins do Dux Shell](https://duxlabs.dev/plugins) conta as
reações 👍 na issue de registro de cada plugin. Uma reação ali ajuda outras
pessoas a encontrar o widget.

<div align="center">

[![Vote no Dux Shell Plugins](https://img.shields.io/badge/Dux%20Shell%20Plugins-%F0%9F%91%8D%20vote-8B5CF6?style=for-the-badge)](https://github.com/duxlabs-dev/dux-plugin-registry/issues/353)
[![Estrela no GitHub](https://img.shields.io/github/stars/bernardopg/mediaPlayer?style=for-the-badge&color=FFC400&label=estrela)](https://github.com/bernardopg/mediaPlayer/stargazers)

[![GitHub Sponsors](https://img.shields.io/badge/GitHub%20Sponsors-EA4AAA?style=for-the-badge&logo=githubsponsors&logoColor=white)](https://github.com/sponsors/bernardopg)
[![Ko-fi](https://img.shields.io/badge/Ko--fi-FF5E5B?style=for-the-badge&logo=kofi&logoColor=white)](https://ko-fi.com/bernardopg)
[![Buy Me a Coffee](https://img.shields.io/badge/Buy%20Me%20a%20Coffee-FFDD00?style=for-the-badge&logo=buymeacoffee&logoColor=black)](https://buymeacoffee.com/wctwom9emu)

</div>

## 👥 Contribuidores

<div align="center">

<!-- CONTRIBUTORS:START - generated by scripts/render-contributors -->

<a href="https://github.com/arrifat346afs" title="arrifat346afs"><img src="https://avatars.githubusercontent.com/u/175629439?v=4&amp;s=112" width="56" height="56" alt="arrifat346afs" /></a>
<a href="https://github.com/bernardopg" title="bernardopg"><img src="https://avatars.githubusercontent.com/u/69475128?v=4&amp;s=112" width="56" height="56" alt="bernardopg" /></a>
<a href="https://github.com/buraakkcayir" title="buraakkcayir"><img src="https://avatars.githubusercontent.com/u/140912627?v=4&amp;s=112" width="56" height="56" alt="buraakkcayir" /></a>

<!-- CONTRIBUTORS:END -->

</div>

Obrigado a [@arrifat346afs](https://github.com/arrifat346afs), que criou o plugin, e a
[@buraakkcayir](https://github.com/buraakkcayir) pelos cantos arredondados das ondas
([#6](https://github.com/bernardopg/mediaPlayer/pull/6)). A manutenção é de
[@bernardopg](https://github.com/bernardopg).

Contribuições são bem-vindas. Comece pelo [CONTRIBUTING.md](../CONTRIBUTING.md).

## Créditos

Criado por [Abdur Rahman Rifat (@arrifat346afs)](https://github.com/arrifat346afs),
que transferiu o repositório em outubro de 2026. Mantido por
[@bernardopg](https://github.com/bernardopg).

## Licença

[MIT](../LICENSE)
