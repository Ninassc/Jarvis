"""
JARVIS - Assistente Virtual Inteligente
Inspirado no JARVIS do Homem de Ferro
"""

import speech_recognition as sr
import pyttsx3
import datetime
import wikipedia
import webbrowser
import os
import sys
import subprocess
import json
import random
import time
import psutil
import pyjokes
import pywhatkit
import requests
import urllib.parse
import re
from threading import Thread
from pathlib import Path


class Jarvis:
    def __init__(self):
        # Inicialização do reconhecimento de voz
        self.recognizer = sr.Recognizer()
        self.microphone = self._selecionar_microfone()

        # Inicialização da síntese de voz
        self.engine = pyttsx3.init()
        self._configurar_voz()

        # Configurações
        self.nome = "JARVIS"
        self.usuario = "Senhor"
        self.ativo = True
        self.modo_escuta = True

        # Carregar configurações
        self._carregar_config()

        # Comandos disponíveis
        self.comandos = {
            # Saudações
            'saudacao': ['olá', 'oi', 'bom dia', 'boa tarde', 'boa noite', 'jarvis'],

            # Tempo e data
            'hora': ['que horas são', 'hora', 'horas', 'tempo'],
            'data': ['que dia é hoje', 'data', 'dia de hoje'],

            # Wikipedia
            'wikipedia': ['pesquise no wikipedia', 'wikipedia', 'procure no wikipedia'],

            # Web
            'youtube': ['abra o youtube', 'youtube', 'toque no youtube', 'toque música', 'toque no youtube'],
            'google': ['abra o google', 'google', 'pesquise no google', 'pesquise'],
            'github': ['abra o github', 'github'],

            # Sistema
            'desligar': ['desligue o computador', 'desligar computador', 'desligar'],
            'reiniciar': ['reinicie o computador', 'reiniciar computador', 'reiniciar'],
            'bloquear': ['bloqueie o computador', 'bloquear computador', 'bloquear tela'],
            'volume': ['volume', 'aumente o volume', 'diminua o volume', 'mudo', 'silencie'],
            'brilho': ['brilho', 'aumente o brilho', 'diminua o brilho'],
            'captura': ['captura de tela', 'print', 'screenshot', 'tire uma foto da tela'],

            # Informações do sistema
            'bateria': ['bateria', 'nível da bateria', 'carga da bateria'],
            'cpu': ['processador', 'cpu', 'uso do processador'],
            'memoria': ['memória', 'ram', 'uso de memória'],
            'disco': ['disco', 'armazenamento', 'espaço em disco', 'hdd', 'ssd'],
            'rede': ['rede', 'internet', 'ip', 'conexão'],

            # Aplicações
            'notepad': ['abra o bloco de notas', 'bloco de notas', 'notepad'],
            'calculadora': ['abra a calculadora', 'calculadora'],
            'cmd': ['abra o prompt de comando', 'prompt de comando', 'cmd', 'terminal'],
            'explorador': ['abra o explorador de arquivos', 'explorador de arquivos', 'arquivos'],
            'gerenciador': ['gerenciador de tarefas', 'task manager', 'gerenciador'],
            'configuracoes': ['configurações', 'configuração', 'settings'],

            # Utilitários
            'timer': ['timer', 'temporizador', 'cronômetro', 'alarme'],
            'calculo': ['calcule', 'quanto é', 'faça a conta', 'matemática'],
            'moeda': ['cotação', 'moeda', 'dólar', 'euro', 'bitcoin', 'converter moeda'],
            'traduzir': ['traduza', 'traduzir', 'tradução', 'em inglês', 'em espanhol'],
            'nota': ['anote', 'nota', 'lembrete', 'lembre me', 'salve isso'],

            # Entretenimento
            'piada': ['conte uma piada', 'piada', 'me faça rir'],
            'musica': ['toque música', 'música', 'toque no spotify', 'spotify'],
            'fato': ['fato curioso', 'curiosidade', 'fato', 'sabia que'],

            # Controle do Jarvis
            'parar': ['pare', 'para', 'calado', 'silêncio', 'tchau', 'adeus', 'até logo'],
            'ajuda': ['ajuda', 'comandos', 'o que você faz', 'help'],
            'nome': ['qual seu nome', 'como se chama', 'seu nome'],
            'versao': ['versão', 'version', 'qual sua versão'],

            # Clima (requer API key)
            'clima': ['clima', 'tempo', 'temperatura', 'previsão do tempo', 'como está o tempo'],
        }

        # Ajustar ruído ambiente
        self._ajustar_ruido()

        # Calibração adicional - testa o microfone
        self._calibrar_microfone()

        self.falar(f"Olá {self.usuario}, sou o {self.nome}. Como posso ajudar?")

    def _carregar_config(self):
        """Carrega configurações do arquivo .env se existir"""
        self.config = {}
        env_path = Path(".env")
        if env_path.exists():
            with open(env_path, 'r', encoding='utf-8') as f:
                for line in f:
                    line = line.strip()
                    if line and not line.startswith('#') and '=' in line:
                        key, value = line.split('=', 1)
                        self.config[key.strip()] = value.strip()

    def _configurar_voz(self):
        """Configura a voz do assistente"""
        voices = self.engine.getProperty('voices')
        # Tenta encontrar uma voz em português
        for voice in voices:
            if 'portuguese' in voice.name.lower() or 'brazil' in voice.name.lower() or 'pt-br' in voice.id.lower():
                self.engine.setProperty('voice', voice.id)
                break
        else:
            # Se não encontrar, usa a primeira voz disponível
            if voices:
                self.engine.setProperty('voice', voices[0].id)

        self.engine.setProperty('rate', 180)  # Velocidade da fala
        self.engine.setProperty('volume', 1.0)  # Volume (0.0 a 1.0)

    def _selecionar_microfone(self):
        """Lista microfones disponíveis e permite selecionar o melhor"""
        print("\n--- Microfones Disponíveis ---")
        mic_list = sr.Microphone.list_microphone_names()
        for i, name in enumerate(mic_list):
            print(f"  [{i}] {name}")

        # Tenta usar o microfone padrão do Windows (geralmente o melhor)
        # Mas permite override via variável de ambiente
        import os
        mic_index = os.environ.get('JARVIS_MIC_INDEX')
        if mic_index is not None:
            try:
                mic_index = int(mic_index)
                if 0 <= mic_index < len(mic_list):
                    print(f"Usando microfone [{mic_index}]: {mic_list[mic_index]}")
                    return sr.Microphone(device_index=mic_index)
            except ValueError:
                pass

        # Usa o padrão
        print("Usando microfone padrão do sistema")
        return sr.Microphone()

    def _ajustar_ruido(self):
        """Ajusta o reconhecedor para o ruído ambiente"""
        with self.microphone as source:
            print("Ajustando para ruído ambiente... (fique em silêncio por 3 segundos)")
            # Aumenta duração para captar melhor o ruído de fundo
            self.recognizer.adjust_for_ambient_noise(source, duration=3)

            # Configurações otimizadas para fala contínua
            self.recognizer.dynamic_energy_threshold = True  # Ajusta automaticamente
            self.recognizer.energy_threshold = 300  # Valor inicial mais sensível
            self.recognizer.pause_threshold = 1.5  # Tempo de pausa para considerar fim da frase (segundos)
            self.recognizer.phrase_threshold = 0.3  # Mínimo de áudio para considerar frase
            self.recognizer.non_speaking_duration = 1.0  # Duração de não-fala para finalizar

            print(f"Pronto! Energy threshold: {self.recognizer.energy_threshold}")

    def _calibrar_microfone(self):
        """Calibração adicional do microfone com teste de áudio"""
        print("\n--- Calibração do Microfone ---")
        print("Vou ouvir por 5 segundos para calibrar. Fale algo naturalmente...")
        with self.microphone as source:
            try:
                audio = self.recognizer.listen(source, timeout=5, phrase_time_limit=5)
                texto = self.recognizer.recognize_google(audio, language='pt-BR')
                print(f"Teste captado: '{texto}'")
                print(f"Energy threshold final: {self.recognizer.energy_threshold}")
            except sr.UnknownValueError:
                print("Não captou fala no teste, mas calibração de ruído foi feita.")
            except sr.RequestError:
                print("Sem conexão para teste, mas calibração local feita.")
            except Exception as e:
                print(f"Teste pulado: {e}")
        print("--- Calibração Concluída ---\n")

    def falar(self, texto):
        """Faz o JARVIS falar"""
        print(f"{self.nome}: {texto}")
        self.engine.say(texto)
        self.engine.runAndWait()

    def ouvir(self):
        """Ouve o comando de voz do usuário"""
        with self.microphone as source:
            print("Ouvindo... (pode falar normalmente)")
            try:
                # Aumenta timeout e phrase_time_limit para frases mais longas
                audio = self.recognizer.listen(
                    source,
                    timeout=10,          # Espera até 10s para começar a falar
                    phrase_time_limit=15  # Permite frases de até 15 segundos
                )
                print("Processando...")
                comando = self.recognizer.recognize_google(audio, language='pt-BR')
                print(f"Você disse: {comando}")
                return comando.lower()
            except sr.WaitTimeoutError:
                # Timeout é normal - ninguém falou nada
                return ""
            except sr.UnknownValueError:
                print("Não entendi o que foi dito...")
                return ""
            except sr.RequestError as e:
                print(f"Erro no serviço de reconhecimento: {e}")
                self.falar("Desculpe, estou com problemas de conexão.")
                return ""

    def _verificar_comando(self, comando, categoria):
        """Verifica se o comando pertence a uma categoria"""
        return any(palavra in comando for palavra in self.comandos[categoria])

    def _extrair_termo_pesquisa(self, comando, palavras_chave):
        """Extrai o termo de pesquisa removendo palavras-chave"""
        termo = comando
        for palavra in palavras_chave:
            termo = termo.replace(palavra, '')
        return termo.strip()

    def _buscar_youtube_oficial(self, termo):
        """
        Busca no YouTube priorizando canais oficiais (VEVO, canais verificados)
        Retorna a URL do primeiro resultado oficial ou o primeiro resultado geral
        """
        try:
            # Termos que indicam canal oficial
            termos_oficiais = [
                f"{termo} official",
                f"{termo} vevo",
                f"{termo} official video",
                f"{termo} audio oficial",
                termo
            ]

            # Headers para parecer um navegador real
            headers = {
                'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36'
            }

            for busca in termos_oficiais:
                query = urllib.parse.quote(busca)
                url = f"https://www.youtube.com/results?search_query={query}"

                response = requests.get(url, headers=headers, timeout=10)
                html = response.text

                # Procura por video IDs no HTML
                # Padrão mais robusto para extrair video IDs
                video_ids = re.findall(r'"videoId":"([a-zA-Z0-9_-]{11})"', html)
                titulos = re.findall(r'"title":{"runs":\[{"text":"([^"]+)"}', html)

                # Filtra por canais oficiais
                for i, vid in enumerate(video_ids[:10]):
                    titulo = titulos[i] if i < len(titulos) else ""
                    titulo_lower = titulo.lower()

                    # Prioriza: VEVO, Official, canal verificado, audio oficial
                    if any(palavra in titulo_lower for palavra in ['vevo', 'official', 'oficial', 'audio oficial', 'official audio', 'official video']):
                        return f"https://www.youtube.com/watch?v={vid}"

                # Se não achou oficial, retorna o primeiro resultado
                if video_ids:
                    return f"https://www.youtube.com/watch?v={video_ids[0]}"

        except Exception as e:
            print(f"Erro na busca YouTube: {e}")

        # Fallback: usa pywhatkit
        return None

    def executar_comando(self, comando):
        """Executa o comando baseado na categoria identificada"""
        if not comando:
            return True

        # Saudação
        if self._verificar_comando(comando, 'saudacao'):
            self._responder_saudacao()

        # Hora
        elif self._verificar_comando(comando, 'hora'):
            self._dizer_hora()

        # Data
        elif self._verificar_comando(comando, 'data'):
            self._dizer_data()

        # Wikipedia
        elif self._verificar_comando(comando, 'wikipedia'):
            self._pesquisar_wikipedia(comando)

        # YouTube - com prioridade para canais oficiais
        elif self._verificar_comando(comando, 'youtube'):
            termo = self._extrair_termo_pesquisa(comando, self.comandos['youtube'])
            if termo:
                self.falar(f"Procurando {termo} no YouTube, priorizando canais oficiais...")
                url = self._buscar_youtube_oficial(termo)
                if url:
                    self.falar(f"Tocando {termo} no YouTube")
                    webbrowser.open(url)
                else:
                    self.falar(f"Tocando {termo} no YouTube")
                    pywhatkit.playonyt(termo)
            else:
                self.falar("Abrindo YouTube")
                webbrowser.open("https://www.youtube.com")

        # Google
        elif self._verificar_comando(comando, 'google'):
            termo = self._extrair_termo_pesquisa(comando, self.comandos['google'])
            if termo:
                self.falar(f"Pesquisando {termo} no Google")
                pywhatkit.search(termo)
            else:
                self.falar("Abrindo Google")
                webbrowser.open("https://www.google.com")

        # GitHub
        elif self._verificar_comando(comando, 'github'):
            self.falar("Abrindo GitHub")
            webbrowser.open("https://github.com")

        # Desligar computador
        elif self._verificar_comando(comando, 'desligar'):
            self.falar("Desligando o computador em 10 segundos. Para cancelar, diga cancelar.")
            time.sleep(10)
            os.system("shutdown /s /t 1")

        # Reiniciar computador
        elif self._verificar_comando(comando, 'reiniciar'):
            self.falar("Reiniciando o computador em 10 segundos.")
            time.sleep(10)
            os.system("shutdown /r /t 1")

        # Bloquear tela
        elif self._verificar_comando(comando, 'bloquear'):
            self.falar("Bloqueando a tela")
            os.system("rundll32.exe user32.dll,LockWorkStation")

        # Volume
        elif self._verificar_comando(comando, 'volume'):
            self._controlar_volume(comando)

        # Brilho
        elif self._verificar_comando(comando, 'brilho'):
            self._controlar_brilho(comando)

        # Captura de tela
        elif self._verificar_comando(comando, 'captura'):
            self._capturar_tela()

        # Bateria
        elif self._verificar_comando(comando, 'bateria'):
            self._verificar_bateria()

        # CPU
        elif self._verificar_comando(comando, 'cpu'):
            self._verificar_cpu()

        # Memória
        elif self._verificar_comando(comando, 'memoria'):
            self._verificar_memoria()

        # Disco
        elif self._verificar_comando(comando, 'disco'):
            self._verificar_disco()

        # Rede
        elif self._verificar_comando(comando, 'rede'):
            self._verificar_rede()

        # Bloco de notas
        elif self._verificar_comando(comando, 'notepad'):
            self.falar("Abrindo Bloco de Notas")
            subprocess.Popen(["notepad.exe"])

        # Calculadora
        elif self._verificar_comando(comando, 'calculadora'):
            self.falar("Abrindo Calculadora")
            subprocess.Popen(["calc.exe"])

        # Prompt de comando
        elif self._verificar_comando(comando, 'cmd'):
            self.falar("Abrindo Prompt de Comando")
            subprocess.Popen(["cmd.exe"])

        # Explorador de arquivos
        elif self._verificar_comando(comando, 'explorador'):
            self.falar("Abrindo Explorador de Arquivos")
            subprocess.Popen(["explorer.exe"])

        # Gerenciador de tarefas
        elif self._verificar_comando(comando, 'gerenciador'):
            self.falar("Abrindo Gerenciador de Tarefas")
            subprocess.Popen(["taskmgr.exe"])

        # Configurações
        elif self._verificar_comando(comando, 'configuracoes'):
            self.falar("Abrindo Configurações do Windows")
            subprocess.Popen(["start", "ms-settings:"], shell=True)

        # Timer
        elif self._verificar_comando(comando, 'timer'):
            self._definir_timer(comando)

        # Cálculo
        elif self._verificar_comando(comando, 'calculo'):
            self._calcular(comando)

        # Moeda
        elif self._verificar_comando(comando, 'moeda'):
            self._cotacao_moeda(comando)

        # Traduzir
        elif self._verificar_comando(comando, 'traduzir'):
            self._traduzir(comando)

        # Nota/Lembrete
        elif self._verificar_comando(comando, 'nota'):
            self._criar_nota(comando)

        # Piada
        elif self._verificar_comando(comando, 'piada'):
            piada = pyjokes.get_joke(language='pt')
            self.falar(piada)

        # Música (Spotify)
        elif self._verificar_comando(comando, 'musica'):
            termo = self._extrair_termo_pesquisa(comando, ['toque música', 'música', 'toque no spotify', 'spotify'])
            if termo:
                self.falar(f"Tocando {termo} no Spotify")
                webbrowser.open(f"https://open.spotify.com/search/{urllib.parse.quote(termo)}")
            else:
                self.falar("Abrindo Spotify")
                webbrowser.open("https://open.spotify.com")

        # Fato curioso
        elif self._verificar_comando(comando, 'fato'):
            self._fato_curioso()

        # Parar
        elif self._verificar_comando(comando, 'parar'):
            self.falar(f"Até logo, {self.usuario}!")
            self.ativo = False
            return False

        # Ajuda
        elif self._verificar_comando(comando, 'ajuda'):
            self._mostrar_ajuda()

        # Nome
        elif self._verificar_comando(comando, 'nome'):
            self.falar(f"Sou o {self.nome}, seu assistente virtual pessoal.")

        # Versão
        elif self._verificar_comando(comando, 'versao'):
            self.falar("Sou o JARVIS versão 2.0, seu assistente virtual avançado.")

        # Clima
        elif self._verificar_comando(comando, 'clima'):
            self._verificar_clima(comando)

        # Recalibrar microfone
        elif 'recalibrar' in comando or 'calibrar microfone' in comando:
            self.falar("Recalibrando microfone...")
            self._ajustar_ruido()
            self._calibrar_microfone()

        # Comando não reconhecido
        else:
            self.falar("Desculpe, não entendi esse comando. Diga ajuda para ver os comandos disponíveis.")

        return True

    # ==================== NOVAS FUNCIONALIDADES ====================

    def _controlar_volume(self, comando):
        """Controla o volume do sistema"""
        try:
            from ctypes import cast, POINTER
            from comtypes import CLSCTX_ALL
            from pycaw.pycaw import AudioUtilities, IAudioEndpointVolume

            devices = AudioUtilities.GetSpeakers()
            interface = devices.Activate(IAudioEndpointVolume._iid_, CLSCTX_ALL, None)
            volume = cast(interface, POINTER(IAudioEndpointVolume))

            atual = int(volume.GetMasterVolumeLevelScalar() * 100)

            if 'aumente' in comando or 'mais alto' in comando or 'aumenta' in comando:
                novo = min(100, atual + 20)
                volume.SetMasterVolumeLevelScalar(novo / 100, None)
                self.falar(f"Volume aumentado para {novo} por cento")
            elif 'diminua' in comando or 'mais baixo' in comando or 'abaixe' in comando or 'diminui' in comando:
                novo = max(0, atual - 20)
                volume.SetMasterVolumeLevelScalar(novo / 100, None)
                self.falar(f"Volume diminuído para {novo} por cento")
            elif 'mudo' in comando or 'silencie' in comando:
                volume.SetMute(1, None)
                self.falar("Volume silenciado")
            else:
                self.falar(f"O volume atual está em {atual} por cento")
        except ImportError:
            self.falar("Controle de volume não disponível. Instale pycaw e comtypes.")
        except Exception as e:
            self.falar("Erro ao controlar volume")
            print(f"Erro volume: {e}")

    def _controlar_brilho(self, comando):
        """Controla o brilho da tela (Windows)"""
        try:
            import wmi
            c = wmi.WMI(namespace='wmi')
            monitores = c.WmiMonitorBrightnessMethods()

            if not monitores:
                self.falar("Não foi possível acessar o controle de brilho")
                return

            monitor = monitores[0]

            if 'aumente' in comando or 'mais alto' in comando or 'aumenta' in comando:
                monitor.WmiSetBrightness(100, 0)
                self.falar("Brilho aumentado para o máximo")
            elif 'diminua' in comando or 'mais baixo' in comando or 'abaixe' in comando or 'diminui' in comando:
                monitor.WmiSetBrightness(30, 0)
                self.falar("Brilho diminuído")
            else:
                # Pega brilho atual
                brilho_atual = c.WmiMonitorBrightness()[0].CurrentBrightness
                self.falar(f"O brilho atual está em {brilho_atual} por cento")
        except ImportError:
            self.falar("Controle de brilho não disponível. Instale wmi.")
        except Exception as e:
            self.falar("Erro ao controlar brilho. Funciona apenas em notebooks.")
            print(f"Erro brilho: {e}")

    def _capturar_tela(self):
        """Tira uma captura de tela e salva"""
        try:
            import pyautogui
            timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
            pasta = Path("Capturas_JARVIS")
            pasta.mkdir(exist_ok=True)
            arquivo = pasta / f"captura_{timestamp}.png"

            screenshot = pyautogui.screenshot()
            screenshot.save(arquivo)
            self.falar(f"Captura de tela salva em {arquivo}")
        except ImportError:
            self.falar("Instale pyautogui para capturas de tela")
        except Exception as e:
            self.falar("Erro ao capturar tela")
            print(f"Erro captura: {e}")

    def _verificar_disco(self):
        """Verifica espaço em disco"""
        try:
            discos = psutil.disk_partitions()
            for disco in discos:
                try:
                    uso = psutil.disk_usage(disco.mountpoint)
                    livre_gb = round(uso.free / (1024**3), 1)
                    total_gb = round(uso.total / (1024**3), 1)
                    percentual = uso.percent
                    self.falar(f"Disco {disco.device}: {livre_gb} gigabytes livres de {total_gb} total. {percentual} por cento usado.")
                except PermissionError:
                    continue
        except Exception as e:
            self.falar("Erro ao verificar disco")
            print(f"Erro disco: {e}")

    def _verificar_rede(self):
        """Verifica informações de rede"""
        try:
            # IP externo
            ip_externo = requests.get('https://api.ipify.org', timeout=5).text
            self.falar(f"Seu IP externo é {ip_externo}")

            # IPs locais
            import socket
            hostname = socket.gethostname()
            ip_local = socket.gethostbyname(hostname)
            self.falar(f"IP local: {ip_local}")

            # Status da conexão
            stats = psutil.net_io_counters()
            enviado_mb = round(stats.bytes_sent / (1024**2), 1)
            recebido_mb = round(stats.bytes_recv / (1024**2), 1)
            self.falar(f"Dados enviados: {enviado_mb} megabytes. Recebidos: {recebido_mb} megabytes.")
        except Exception as e:
            self.falar("Erro ao verificar rede")
            print(f"Erro rede: {e}")

    def _definir_timer(self, comando):
        """Define um timer/alarme"""
        # Extrai números do comando
        numeros = re.findall(r'\d+', comando)
        if not numeros:
            self.falar("Por quantos minutos ou segundos?")
            resposta = self.ouvir()
            numeros = re.findall(r'\d+', resposta)

        if numeros:
            valor = int(numeros[0])
            if 'segundo' in comando or 'segundos' in comando:
                self.falar(f"Timer de {valor} segundos iniciado")
                time.sleep(valor)
                self.falar("Tempo esgotado!")
            elif 'hora' in comando or 'horas' in comando:
                self.falar(f"Timer de {valor} horas iniciado")
                time.sleep(valor * 3600)
                self.falar("Tempo esgotado!")
            else:
                # Assume minutos por padrão
                self.falar(f"Timer de {valor} minutos iniciado")
                time.sleep(valor * 60)
                self.falar("Tempo esgotado!")
        else:
            self.falar("Não entendi o tempo. Tente dizer: timer de 5 minutos")

    def _calcular(self, comando):
        """Faz cálculos matemáticos"""
        # Remove palavras de comando
        expressao = comando
        for palavra in ['calcule', 'quanto é', 'faça a conta', 'matemática', 'conta']:
            expressao = expressao.replace(palavra, '')

        # Substitui palavras por operadores
        expressao = expressao.replace('vezes', '*').replace('x', '*').replace('multiplicado', '*')
        expressao = expressao.replace('dividido', '/').replace('dividido por', '/')
        expressao = expressao.replace('mais', '+').replace('menos', '-')
        expressao = expressao.replace('elevado a', '**').replace('ao quadrado', '**2').replace('ao cubo', '**3')
        expressao = expressao.replace('raiz quadrada de', 'sqrt(').replace('raiz de', 'sqrt(')

        expressao = expressao.strip()

        if not expressao:
            self.falar("Qual conta você quer que eu faça?")
            return

        try:
            # Segurança: apenas permite caracteres matemáticos
            if re.match(r'^[\d+\-*/().\s]+$', expressao.replace('sqrt', '')):
                # Adiciona sqrt se necessário
                if 'sqrt' in expressao:
                    import math
                    resultado = eval(expressao, {"__builtins__": {}}, {"sqrt": math.sqrt})
                else:
                    resultado = eval(expressao, {"__builtins__": {}}, {})
                self.falar(f"O resultado é {resultado}")
            else:
                self.falar("Expressão inválida para cálculo")
        except Exception as e:
            self.falar("Erro ao calcular. Tente uma expressão mais simples.")
            print(f"Erro cálculo: {e}")

    def _cotacao_moeda(self, comando):
        """Busca cotação de moedas"""
        try:
            # APIs gratuitas de cotação
            url = "https://economia.awesomeapi.com.br/json/last/USD-BRL,EUR-BRL,BTC-BRL"
            response = requests.get(url, timeout=5)
            dados = response.json()

            usd = float(dados['USDBRL']['bid'])
            eur = float(dados['EURBRL']['bid'])
            btc = float(dados['BTCBRL']['bid'])

            if 'dólar' in comando or 'dolar' in comando:
                self.falar(f"Dólar está a {usd:.2f} reais")
            elif 'euro' in comando:
                self.falar(f"Euro está a {eur:.2f} reais")
            elif 'bitcoin' in comando or 'btc' in comando:
                self.falar(f"Bitcoin está a {btc:,.2f} reais")
            else:
                self.falar(f"Cotações atuais: Dólar {usd:.2f}, Euro {eur:.2f}, Bitcoin {btc:,.2f} reais")
        except Exception as e:
            self.falar("Erro ao buscar cotações")
            print(f"Erro moeda: {e}")

    def _traduzir(self, comando):
        """Traduz texto (usa Google Translate via web)"""
        # Extrai o texto para traduzir
        texto = comando
        for palavra in ['traduza', 'traduzir', 'tradução', 'em inglês', 'em espanhol', 'para inglês', 'para espanhol']:
            texto = texto.replace(palavra, '')
        texto = texto.strip()

        if not texto:
            self.falar("O que você quer que eu traduza?")
            texto = self.ouvir()

        if texto:
            # Detecta idioma alvo
            if 'inglês' in comando or 'english' in comando:
                lang = 'en'
            elif 'espanhol' in comando:
                lang = 'es'
            else:
                lang = 'en'  # padrão inglês

            # Abre Google Translate
            url = f"https://translate.google.com/?sl=auto&tl={lang}&text={urllib.parse.quote(texto)}"
            webbrowser.open(url)
            self.falar(f"Abrindo tradução de {texto} para {lang}")

    def _criar_nota(self, comando):
        """Cria uma nota/lembrete em arquivo"""
        texto = comando
        for palavra in ['anote', 'nota', 'lembrete', 'lembre me', 'salve isso']:
            texto = texto.replace(palavra, '')
        texto = texto.strip()

        if not texto:
            self.falar("O que você quer que eu anote?")
            texto = self.ouvir()

        if texto:
            pasta = Path("Notas_JARVIS")
            pasta.mkdir(exist_ok=True)
            arquivo = pasta / f"nota_{datetime.datetime.now().strftime('%Y%m%d_%H%M%S')}.txt"

            with open(arquivo, 'w', encoding='utf-8') as f:
                f.write(f"Data: {datetime.datetime.now().strftime('%d/%m/%Y %H:%M')}\n")
                f.write(f"Nota: {texto}\n")

            self.falar(f"Nota salva: {texto}")

    def _fato_curioso(self):
        """Busca um fato curioso aleatório"""
        try:
            url = "https://uselessfacts.jsph.pl/random.json?language=pt"
            response = requests.get(url, timeout=5)
            dados = response.json()
            fato = dados.get('text', '')
            if fato:
                self.falar(f"Fato curioso: {fato}")
            else:
                self.falar("Não consegui buscar um fato curioso agora.")
        except Exception as e:
            self.falar("Erro ao buscar fato curioso")
            print(f"Erro fato: {e}")

    def _verificar_clima(self, comando):
        """Verifica o clima usando OpenWeatherMap API"""
        api_key = self.config.get('OPENWEATHER_API_KEY')

        if not api_key or api_key == 'sua_chave_aqui':
            self.falar("Para ver o clima, preciso de uma chave da API OpenWeatherMap. "
                      "Adicione no arquivo .env. Por enquanto, abro o site do tempo.")
            webbrowser.open("https://www.climatempo.com.br")
            return

        # Extrai cidade do comando
        cidade = "São Paulo"  # padrão
        for palavra in ['clima', 'tempo', 'temperatura', 'previsão do tempo', 'como está o tempo', 'em', 'na', 'no']:
            comando = comando.replace(palavra, '')
        cidade = comando.strip() or cidade

        try:
            url = f"http://api.openweathermap.org/data/2.5/weather?q={urllib.parse.quote(cidade)}&appid={api_key}&units=metric&lang=pt_br"
            response = requests.get(url, timeout=10)
            dados = response.json()

            if response.status_code == 200:
                temp = dados['main']['temp']
                sensacao = dados['main']['feels_like']
                descricao = dados['weather'][0]['description']
                umidade = dados['main']['humidity']
                vento = dados['wind']['speed']

                self.falar(f"Clima em {cidade}: {descricao}. Temperatura de {temp:.0f} graus, sensação de {sensacao:.0f} graus. "
                          f"Umidade {umidade} por cento. Vento {vento} metros por segundo.")
            else:
                self.falar(f"Não encontrei informações para {cidade}")
        except Exception as e:
            self.falar("Erro ao buscar clima")
            print(f"Erro clima: {e}")

    # ==================== FUNCIONALIDADES ORIGINAIS ====================

    def _responder_saudacao(self):
        """Responde a saudações baseadas na hora do dia"""
        hora = datetime.datetime.now().hour
        if 5 <= hora < 12:
            self.falar(f"Bom dia, {self.usuario}!")
        elif 12 <= hora < 18:
            self.falar(f"Boa tarde, {self.usuario}!")
        else:
            self.falar(f"Boa noite, {self.usuario}!")

    def _dizer_hora(self):
        """Diz a hora atual"""
        agora = datetime.datetime.now()
        hora_formatada = agora.strftime("%H horas e %M minutos")
        self.falar(f"São {hora_formatada}")

    def _dizer_data(self):
        """Diz a data atual"""
        agora = datetime.datetime.now()
        data_formatada = agora.strftime("%d de %B de %Y")
        self.falar(f"Hoje é {data_formatada}")

    def _pesquisar_wikipedia(self, comando):
        """Pesquisa no Wikipedia"""
        termo = self._extrair_termo_pesquisa(comando, self.comandos['wikipedia'])
        if not termo:
            self.falar("O que você gostaria que eu pesquisasse no Wikipedia?")
            termo = self.ouvir()

        if termo:
            try:
                wikipedia.set_lang("pt")
                resultado = wikipedia.summary(termo, sentences=3)
                self.falar(f"Segundo o Wikipedia: {resultado}")
            except wikipedia.exceptions.DisambiguationError as e:
                self.falar(f"Encontrei vários resultados para {termo}. Seja mais específico.")
            except wikipedia.exceptions.PageError:
                self.falar(f"Não encontrei nada sobre {termo} no Wikipedia.")
            except Exception as e:
                self.falar("Ocorreu um erro ao pesquisar no Wikipedia.")

    def _verificar_bateria(self):
        """Verifica o nível da bateria"""
        try:
            bateria = psutil.sensors_battery()
            if bateria:
                percentual = bateria.percent
                carregando = "carregando" if bateria.power_plugged else "não está carregando"
                tempo = ""
                if not bateria.power_plugged and bateria.secsleft != psutil.POWER_TIME_UNLIMITED:
                    horas = bateria.secsleft // 3600
                    mins = (bateria.secsleft % 3600) // 60
                    tempo = f" Duração estimada: {horas} horas e {mins} minutos."
                self.falar(f"A bateria está em {percentual} por cento e {carregando}.{tempo}")
            else:
                self.falar("Não foi possível obter informações da bateria. Talvez esteja em um desktop.")
        except Exception:
            self.falar("Não foi possível verificar a bateria.")

    def _verificar_cpu(self):
        """Verifica o uso do CPU"""
        try:
            uso = psutil.cpu_percent(interval=1)
            nucleos = psutil.cpu_count()
            freq = psutil.cpu_freq()
            freq_atual = f"{freq.current:.0f}MHz" if freq else "desconhecida"
            self.falar(f"Processador: {nucleos} núcleos, frequência {freq_atual}. Uso atual: {uso} por cento.")
        except Exception:
            self.falar("Não foi possível verificar o processador.")

    def _verificar_memoria(self):
        """Verifica o uso de memória"""
        try:
            memoria = psutil.virtual_memory()
            total_gb = round(memoria.total / (1024**3), 1)
            disp_gb = round(memoria.available / (1024**3), 1)
            self.falar(f"Memória RAM: {total_gb} gigabytes total. {disp_gb} gigabytes disponíveis. {memoria.percent} por cento em uso.")
        except Exception:
            self.falar("Não foi possível verificar a memória.")

    def _mostrar_ajuda(self):
        """Mostra os comandos disponíveis"""
        ajuda = """
╔═══════════════════════════════════════════════════════════════════════╗
║                    JARVIS - COMANDOS DISPONÍVEIS                     ║
╠═══════════════════════════════════════════════════════════════════════╣
║ SAUDAÇÕES:  Olá, Oi, Bom dia, Boa tarde, Boa noite, Jarvis           ║
║ HORA/DATA:  Que horas são, Que dia é hoje                            ║
║ WIKIPEDIA:  Pesquise no Wikipedia [termo]                            ║
║ YOUTUBE:    Toque [música] no YouTube (prioriza canais oficiais)     ║
║ GOOGLE:     Pesquise [termo] no Google                               ║
║ GITHUB:     Abra o GitHub                                            ║
╠═══════════════════════════════════════════════════════════════════════╣
║ SISTEMA:                                                             ║
║   Desligar/Reiniciar/Bloquear computador                             ║
║   Volume: aumente/diminua/mudo                                       ║
║   Brilho: aumente/diminua (notebooks)                                ║
║   Captura de tela / Print                                            ║
║   Gerenciador de tarefas / Configurações                             ║
╠═══════════════════════════════════════════════════════════════════════╣
║ INFO SISTEMA:                                                        ║
║   Bateria, CPU, Memória, Disco, Rede (IP, tráfego)                   ║
╠═══════════════════════════════════════════════════════════════════════╣
║ APLICATIVOS:                                                         ║
║   Bloco de notas, Calculadora, CMD, Explorador                       ║
╠═══════════════════════════════════════════════════════════════════════╣
║ UTILITÁRIOS:                                                         ║
║   Timer: "timer de 5 minutos" / "timer de 30 segundos"               ║
║   Cálculo: "calcule 5 vezes 12" / "quanto é 100 dividido por 4"      ║
║   Moeda: "cotação dólar" / "cotação euro" / "cotação bitcoin"        ║
║   Traduzir: "traduza hello para português"                           ║
║   Nota: "anote comprar pão" / "lembre me de ligar para João"         ║
╠═══════════════════════════════════════════════════════════════════════╣
║ ENTRETENIMENTO:                                                      ║
║   Piada, Fato curioso, Música no Spotify/YouTube                     ║
╠═══════════════════════════════════════════════════════════════════════╣
║ CONTROLE:  Pare/Calado/Tchau, Ajuda, Qual seu nome, Versão           ║
║ CLIMA:     "Clima em São Paulo" (requer API key no .env)             ║
║ MICROFONE: "Recalibrar"                                              ║
╚═══════════════════════════════════════════════════════════════════════╝
        """
        print(ajuda)
        self.falar("Aqui estão todos os comandos. Verifique no terminal a lista completa.")

    def executar(self):
        """Loop principal do JARVIS"""
        print(f"\n{self.nome} v2.0 iniciado. Diga 'ajuda' para ver todos os comandos.")
        print("Dica: Diga 'recalibrar' se o microfone não estiver captando bem.")
        print("Pressione Ctrl+C para sair.\n")

        while self.ativo:
            try:
                comando = self.ouvir()
                if comando:
                    self.ativo = self.executar_comando(comando)
                else:
                    # Se não captou nada, mostra o threshold atual para debug
                    print(f"[Debug] Energy threshold atual: {self.recognizer.energy_threshold}")
            except KeyboardInterrupt:
                self.falar("Até logo!")
                break
            except Exception as e:
                print(f"Erro: {e}")
                self.falar("Ocorreu um erro. Tentando novamente...")


def main():
    """Função principal"""
    print("=" * 60)
    print("    JARVIS - Assistente Virtual Avançado")
    print("    Inspirado no Homem de Ferro | Versão 2.0")
    print("=" * 60)

    jarvis = Jarvis()
    jarvis.executar()


if __name__ == "__main__":
    main()