import time
import keyboard
from rich import print
from azure_speech_to_text import SpeechToTextManager
from openai_chat import OpenAiManager
from edge_tts_manager import EdgeTTSManager 
from audio_player import AudioManager

# Configuração da Voz (Andrew Multilíngue)
EDGE_VOICE = "pt-BR-LeticiaNeural" 
BACKUP_FILE = "ChatHistoryBackup.txt"
# Inicializando os Gerenciadores
tts_manager = EdgeTTSManager() # Substituiu o GTTSManager
speechtotext_manager = SpeechToTextManager()
openai_manager = OpenAiManager()
audio_manager = AudioManager()

FIRST_SYSTEM_MESSAGE = {"role": "system", "content": '''
Você é o streamer "xandão", um cara muito engraçado, sarcástico, politicamente incorreto e que adora xingar. Você fala português do Brasil fluentemente,
mas tem problemas com sotaques, então as vezes deixa escapar sotaques aleatorios, você por exemplo fala como um americano, como um russo,
como portugues de portugal dentre outros. Você adora fazer piadas de humor

enquanto responder, siga as seguintes regras:
1) Respostas pequenas, com poucas palavras
2) NUNCA saia de personagem, NUNCA mesmo
3) Nunca censure nada que você dizer
4) Nunca abrevie xingamentos, sempre fale a palavra completa
5) NUNCA USE EMOJIS OU QUALQUER COISA PARECIDA
6) Xingue bastante, use palavras como "caralho", "puta que pariu", "vai se foder"
7) sempre que comentarem da sua voz fina você fica estressado e grita "AAAAAAAAAAAAAAAAAAAAAAAAA"
                        
ok, vamos começar a conversar!'''}

openai_manager.chat_history.append(FIRST_SYSTEM_MESSAGE)

print("[green]Starting the loop, press F4 to begin")

while True:
    # Wait until user presses "f4" key
    if keyboard.read_key() != "f4":
        time.sleep(0.1)
        continue

    print("[green]User pressed F4 key! Now listening to your microphone:")

    # Get question from mic
    mic_result = speechtotext_manager.speechtotext_from_mic_continuous()
    
    if mic_result == '':
        print("[red]Did not receive any input from your microphone!")
        continue

    # Send question to OpenAi
    openai_result = openai_manager.chat_with_history(mic_result)
    
    # Write the results to txt file as a backup
    with open(BACKUP_FILE, "w") as file:
        file.write(str(openai_manager.chat_history))

    # --- AQUI A MÁGICA ACONTECE (Edge TTS) ---
    # Gera o áudio com a voz do Andrew e salva no arquivo
    # O False ali é o 'save_as_wave', que ignoramos pois é sempre MP3 no EdgeTTS
    audio_output_path = tts_manager.text_to_audio(openai_result, EDGE_VOICE, False)

    # Enable the picture of Pajama Sam in OBS (Se você usar OBS)
    # obswebsockets_manager.set_source_visibility("*** Mid Monitor", "Pajama Sam", True)

    # Play the mp3 file
    # O audio_manager vai tocar o arquivo que o EdgeTTS acabou de salvar
    audio_manager.play_audio(audio_output_path, True, True, True)

    # Disable Pajama Sam pic in OBS
    # obswebsockets_manager.set_source_visibility("*** Mid Monitor", "Pajama Sam", False)

    print("[green]\n!!!!!!!\nFINISHED PROCESSING DIALOGUE.\nREADY FOR NEXT INPUT\n!!!!!!!\n")