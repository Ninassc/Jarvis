# JARVIS - Assistente Virtual em Python v2.0

Um assistente virtual avançado inspirado no JARVIS do Homem de Ferro, que responde a comandos de voz em português com diversas funcionalidades.

## 🚀 Funcionalidades

### 🎤 Reconhecimento de Voz Avançado
- Escuta comandos em português (PT-BR) com configurações otimizadas
- Calibração automática e manual de ruído ambiente
- Seleção de microfone
- Suporte a frases longas (até 15 segundos)

### 🔊 Síntese de Voz
- Responde falando em português
- Velocidade e volume configuráveis
- Detecção automática de voz em português

---

## 📋 Comandos Disponíveis

### 🎵 **YouTube com Canais Oficiais** (NOVO!)
| Comando | Ação |
|---------|------|
| `Toque [música] no YouTube` | Busca e toca priorizando canais oficiais (VEVO, Official, canais verificados) |
| `Abra o YouTube` | Abre o YouTube na página inicial |

**Exemplos:**
- "Toque Bohemian Rhapsody no YouTube" → Abre versão oficial do Queen
- "Toque Billie Jean no YouTube" → Abre versão VEVO do Michael Jackson

---

### 🌐 **Navegação Web**
| Comando | Ação |
|---------|------|
| `Pesquise [termo] no Google` | Pesquisa no Google |
| `Abra o Google` | Abre Google |
| `Abra o GitHub` | Abre GitHub |

---

### ⚙️ **Controle do Sistema** (NOVO!)
| Comando | Ação |
|---------|------|
| `Desligue o computador` | Desliga em 10s (pode cancelar) |
| `Reinicie o computador` | Reinicia em 10s |
| `Bloqueie a tela` | Bloqueia Windows (Win+L) |
| `Aumente/diminua o volume` | Controla volume do sistema (±20%) |
| `Volume mudo` / `Silencie` | Muta/desmuta |
| `Aumente/diminua o brilho` | Controla brilho da tela (notebooks) |
| `Captura de tela` / `Print` | Salva screenshot em pasta `Capturas_JARVIS` |
| `Gerenciador de tarefas` | Abre Task Manager |
| `Configurações` | Abre Settings do Windows |

---

### 📊 **Informações do Sistema** (NOVO!)
| Comando | Ação |
|---------|------|
| `Bateria` | Nível, status (carregando), tempo restante |
| `Processador` / `CPU` | Núcleos, frequência, uso % |
| `Memória` / `RAM` | Total, disponível, uso % |
| `Disco` / `Armazenamento` | Espaço livre/total por partição |
| `Rede` / `Internet` | IP externo, IP local, tráfego de dados |

---

### 🛠️ **Aplicativos**
| Comando | Ação |
|---------|------|
| `Abra o bloco de notas` | Notepad |
| `Abra a calculadora` | Calculadora |
| `Abra o prompt de comando` / `Terminal` | CMD |
| `Abra o explorador de arquivos` | Explorer |

---

### 🧮 **Utilitários Avançados** (NOVO!)
| Comando | Ação |
|---------|------|
| `Timer de 5 minutos` / `Timer de 30 segundos` | Cronômetro com aviso sonoro |
| `Calcule 5 vezes 12` / `Quanto é 100 dividido por 4` | Calculadora matemática |
| `Cotação dólar` / `Cotação euro` / `Cotação bitcoin` | Cotações em tempo real (AwesomeAPI) |
| `Traduza hello para português` | Abre Google Translate |
| `Anote comprar pão` / `Lembre me de ligar para João` | Salva notas em `Notas_JARVIS` |

**Operações matemáticas suportadas:** +, -, *, /, ** (potência), sqrt() (raiz quadrada)

---

### 🎮 **Entretenimento**
| Comando | Ação |
|---------|------|
| `Conte uma piada` | Piadas em português (pyjokes) |
| `Fato curioso` / `Curiosidade` | Fatos aleatórios (uselessfacts API) |
| `Toque música` / `Spotify` | Abre Spotify Web |
| `Toque [música] no Spotify` | Busca no Spotify |

---

### 🌤️ **Clima** (NOVO!)
| Comando | Ação |
|---------|------|
| `Clima em São Paulo` | Temperatura, sensação, umidade, vento, descrição |
| `Como está o tempo` | Clima na cidade padrão |
| `Previsão do tempo` | Abre site se sem API key |

> **Requer:** Chave API OpenWeatherMap no arquivo `.env` (gratuita em openweathermap.org)

---

### 🎛️ **Controle do JARVIS**
| Comando | Ação |
|---------|------|
| `Pare` / `Para` / `Calado` / `Silêncio` / `Tchau` / `Adeus` | Encerra o assistente |
| `Ajuda` / `Comandos` | Mostra esta lista |
| `Qual seu nome` | Apresentação |
| `Versão` | Mostra versão |
| `Recalibrar` / `Calibrar microfone` | Recalibra reconhecimento de voz |

---

## 📦 Instalação

### 1. Entre na pasta do projeto
```bash
cd "D:\Usuario\nina\Pastas\Programacao\Projetos Python\Jarvis"
```

### 2. Instale as dependências
```bash
pip install -r requirements.txt
```

### 3. (Opcional) Configure variáveis de ambiente
```bash
copy .env.example .env
# Edite o .env com suas chaves de API
```

---

## ▶️ Como Executar

```bash
python jarvis.py
```

### Primeira execução:
1. Aguarde a calibração de ruído (3 segundos de silêncio)
2. Fale algo no teste de microfone (5 segundos)
3. Pronto para uso!

---

## ⚙️ Requisitos

- **Python 3.8+**
- **Microfone** funcionando
- **Conexão com internet** (reconhecimento de voz, YouTube, clima, cotações)
- **Windows 10/11** (comandos de sistema nativos)

### Para funcionalidades extras:
```bash
# Controle de volume
pip install pycaw comtypes

# Controle de brilho (notebooks)
pip install wmi

# Captura de tela
pip install pyautogui
```

---

## 🔧 Personalização

Edite `jarvis.py` para:
- **Nome do assistente:** `self.nome = "JARVIS"` (linha ~35)
- **Como ele te chama:** `self.usuario = "Senhor"` (linha ~36)
- **Voz/Velocidade/Volume:** método `_configurar_voz()` (linha ~94)
- **Adicionar comandos:** dicionário `self.comandos` (linha ~41)

### Selecionar microfone específico:
```bash
# Liste microfones
python -m speech_recognition

# Defina o índice (ex: 1)
set JARVIS_MIC_INDEX=1
python jarvis.py
```

---

## 📝 Arquivos Gerados

| Pasta/Arquivo | Descrição |
|--------------|-----------|
| `Capturas_JARVIS/` | Screenshots tiradas por comando |
| `Notas_JARVIS/` | Notas/lembretes salvos |
| `.env` | Suas chaves de API (não versionar) |

---

## 🎯 Exemplos de Uso

```
Você: "Jarvis, toque Bohemian Rhapsody no YouTube"
JARVIS: *Abre versão oficial do Queen no YouTube*

Você: "Qual a cotação do dólar?"
JARVIS: "Dólar está a 5,23 reais"

Você: "Calcule 15 vezes 24 mais 100"
JARVIS: "O resultado é 460"

Você: "Timer de 3 minutos"
JARVIS: "Timer de 3 minutos iniciado" ... (3 min depois) "Tempo esgotado!"

Você: "Anote reunião às 14h com a equipe"
JARVIS: "Nota salva: reunião às 14h com a equipe"

Você: "Clima em Rio de Janeiro"
JARVIS: "Clima no Rio de Janeiro: céu limpo. Temperatura de 28 graus..."
```

---

## 🐛 Solução de Problemas

### "Não entendi o que foi dito"
- Diga **"recalibrar"** para nova calibração
- Verifique se o microfone correto foi selecionado
- Fale mais próximo do microfone
- Reduza ruído de fundo

### Erro de módulo não encontrado
```bash
pip install -r requirements.txt
```

### Controle de volume/brilho não funciona
- Volume: Requer `pycaw` e `comtypes` (apenas Windows)
- Brilho: Requer `wmi` (apenas notebooks Windows)

### Clima não funciona
- Obtenha chave gratuita em https://openweathermap.org/api
- Adicione no `.env`: `OPENWEATHER_API_KEY=sua_chave`

---

## 📄 Licença

Projeto educacional - Livre para uso, estudo e modificação.

---

## 🤝 Contribuições

Sugestões e melhorias são bem-vindas! Ideias:
- Integração com casa inteligente (Home Assistant, MQTT)
- Comandos por WhatsApp/Telegram
- Interface gráfica (Tkinter/PyQt)
- Plugin system para comandos customizados
- Suporte a múltiplos idiomas