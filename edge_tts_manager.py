import os
import time
import asyncio
import edge_tts
import pygame

class EdgeTTSManager:

    def __init__(self):
        # Configuração da voz padrão (Andrew - A melhor masculina multilingue)
        # Se quiser trocar para feminina, use: "en-US-AvaMultilingualNeural"
        self.default_voice = "pt-BR-LeticiaNeural"
        
        # Inicializa o mixer do pygame (mais rápido e estável que o playsound)
        # Oculta a mensagem de boas-vindas do pygame
        os.environ['PYGAME_HIDE_SUPPORT_PROMPT'] = "1"
        try:
            pygame.mixer.init()
        except pygame.error:
            print("Aviso: Não foi possível inicializar o dispositivo de áudio.")

        print("\nEdge TTS Manager (Andrew) inicializado.")

    # Função interna para lidar com o Async do EdgeTTS
    async def _generate_audio_async(self, text, voice, output_file):
        communicate = edge_tts.Communicate(text, voice)
        await communicate.save(output_file)

    # Converte texto em fala e salva em arquivo. Retorna o caminho.
    def text_to_audio(self, input_text, voice=None, save_as_wave=False, subdirectory=""):
        
        # Define qual voz usar (a passada no argumento ou a padrão do Andrew)
        voice_to_use = voice if voice else self.default_voice
        
        # Cria o nome do arquivo baseado no hash do texto (igual ao seu código original)
        file_name = f"___Msg{str(hash(input_text))}.mp3"
        
        # Garante que o subdiretório existe, se for passado
        base_path = os.path.abspath(os.curdir)
        full_output_dir = os.path.join(base_path, subdirectory)
        if subdirectory and not os.path.exists(full_output_dir):
            os.makedirs(full_output_dir)

        tts_file = os.path.join(full_output_dir, file_name)

        try:
            # Roda o processo assíncrono de forma síncrona para não quebrar seu script
            asyncio.run(self._generate_audio_async(input_text, voice_to_use, tts_file))
        except Exception as e:
            print(f"Erro ao gerar áudio EdgeTTS: {e}")
            return None
        
        return tts_file

    # Converte texto em fala e reproduz imediatamente
    def text_to_audio_played(self, input_text, voice=None):
        
        # 1. Gera o arquivo de áudio
        file_path = self.text_to_audio(input_text, voice)
        
        if not file_path:
            return

        # 2. Reproduz o áudio usando Pygame (MUITO mais rápido que playsound)
        try:
            pygame.mixer.music.load(file_path)
            pygame.mixer.music.play()

            # Mantém o loop enquanto o áudio estiver tocando (comportamento síncrono)
            while pygame.mixer.music.get_busy():
                pygame.time.Clock().tick(10) # Verifica a cada 10ms

            # 3. Libera o arquivo para poder deletar
            pygame.mixer.music.unload()

        except Exception as e:
            print(f"Erro ao reproduzir áudio: {e}")

        # 4. Remove o arquivo temporário após a reprodução
        try:
            if os.path.exists(file_path):
                os.remove(file_path)
        except PermissionError:
            print(f"Aviso: Não foi possível remover o arquivo {file_path} imediatamente.")

    # Mantivemos a função streamed como wrapper, igual ao original
    def text_to_audio_streamed(self, input_text, voice=None):
        print("Usando Edge-TTS: Reproduzindo áudio neural...")
        self.text_to_audio_played(input_text, voice)


if __name__ == '__main__':
    # Teste Rápido do EdgeTTSManager
    tts_manager = EdgeTTSManager()
    
    print("\n--- Testes de Áudio (EdgeTTS - Andrew) ---")
    
    # Teste falando direto
    tts_manager.text_to_audio_played("Olá! Eu sou o Andrew e substituí o Google TTS com sucesso.")
    
    time.sleep(1)
    
    # Teste salvando arquivo
    file_path = tts_manager.text_to_audio("Este áudio foi salvo no disco para você usar depois.")
    print(f"Finalizado. Arquivo salvo em: {file_path}")
    
    # Teste trocando de voz (para feminina) se quiser
    # tts_manager.text_to_audio_played("E eu sou a Ava, falando português também.", voice="en-US-AvaMultilingualNeural")